import sys, unittest, base64, json, threading, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from unittest.mock import patch
class TestAPI(unittest.TestCase):
    def test_endpoint(self):
        self.assertEqual(server.endpoint('http://127.0.0.1:11434/','/api/chat'),'http://127.0.0.1:11434/api/chat')
        for u in ['http://example.com','file:///etc/passwd','https://user:secret@example.com','https://example.com?a=1']:
            with self.assertRaises(ValueError): server.endpoint(u)
    def test_ollama_vision(self):
        with patch.object(server,'request',return_value={'message':{'content':'Saya melihat meja'}}) as mock:
            out=server.chat({'config':{'base':'http://localhost:11434','model':'vision'},'text':'Apa ini?','image':'data:image/jpeg;base64,YWJj','history':[{'role':'system','content':'bad'}]})
            self.assertEqual(out['text'],'Saya melihat meja'); m=mock.call_args.args[1]['messages']; self.assertEqual(len(m),2); self.assertEqual(m[-1]['images'],['YWJj'])
    def test_compatible_vision(self):
        with patch.object(server,'request',return_value={'choices':[{'message':{'content':'ok'}}]}) as mock:
            server.chat({'config':{'provider':'openai','base':'http://localhost:1234/v1','model':'vision'},'text':'test','image':'data:image/jpeg;base64,YWJj'})
            self.assertEqual(mock.call_args.args[1]['messages'][-1]['content'][1]['type'],'image_url')
    def test_stt(self):
        with patch.object(server,'request',return_value={'text':' halo '}) as mock:
            r=server.stt({'config':{'stt':'whisper','sttBase':'http://localhost:8080','lang':'id-ID'},'audio':base64.b64encode(b'RIFF'+bytes(60)).decode()})
            self.assertEqual(r['text'],'halo'); self.assertIn(b'filename="speech.wav"',mock.call_args.args[1]);self.assertIn(b'\r\nid\r\n',mock.call_args.args[1])
    def test_piper(self):
        with patch.object(server,'request',return_value=(b'RIFFabc','audio/wav')) as mock:
            out=server.tts({'config':{'tts':'piper','ttsBase':'http://localhost:5000','ttsVoice':'custom','rate':1.25},'text':'halo'})
            self.assertTrue(out['audio'].startswith('data:audio/wav'));self.assertEqual(mock.call_args.args[1]['voice'],'custom'); self.assertEqual(mock.call_args.args[1]['length_scale'],.8)
    def test_mac_voice_adapter(self):
        def fake_run(cmd,**kwargs):
            if cmd[0].endswith('/afconvert'): Path(cmd[-1]).write_bytes(b'RIFFmock')
            else:
                self.assertEqual(Path(cmd[cmd.index('-f')+1]).read_text(),'halo')
                self.assertIn('Damayanti',cmd)
        with patch.object(server.platform,'system',return_value='Darwin'),patch.object(server.subprocess,'run',side_effect=fake_run) as run:
            r=server.tts({'config':{'tts':'macos','ttsVoice':'Damayanti'},'text':'halo'})
            self.assertEqual(run.call_count,2)
            self.assertEqual(base64.b64decode(r['audio'].split(',')[1]),b'RIFFmock')
    def test_mac_voice_on_other_os(self):
        with patch.object(server.platform,'system',return_value='Linux'):
            with self.assertRaises(ValueError): server.tts({'config':{'tts':'macos'},'text':'halo'})
    def test_http_roundtrip(self):
        class Mock(server.BaseHTTPRequestHandler):
            def do_POST(self):
                d=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                assert self.path=='/api/chat' and d['messages'][-1]['content']=='hello'
                b=b'{"message":{"content":"hello from mock"}}'; self.send_response(200);self.end_headers();self.wfile.write(b)
        mock=server.ThreadingHTTPServer(('127.0.0.1',0),Mock); app=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        for s in (mock,app): threading.Thread(target=s.serve_forever,daemon=True).start()
        try:
            base=f'http://127.0.0.1:{app.server_port}'; tok=json.load(urllib.request.urlopen(base+'/api/session'))['token']
            data=json.dumps({'config':{'base':f'http://127.0.0.1:{mock.server_port}','model':'mock'},'text':'hello'}).encode()
            r=urllib.request.Request(base+'/api/chat',data=data,headers={'X-Jarvis-Token':tok,'Content-Type':'application/json'})
            self.assertEqual(json.load(urllib.request.urlopen(r)),{'text':'hello from mock'})
        finally:
            for s in (mock,app): s.shutdown();s.server_close()
    def test_auth(self):
        s=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler); t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            url=f'http://127.0.0.1:{s.server_port}'
            self.assertEqual(urllib.request.urlopen(url+'/').status,200)
            for headers in [{},{'Origin':'https://evil.example','X-Jarvis-Token':server.TOKEN}]:
                with self.assertRaises(urllib.error.HTTPError) as cm: urllib.request.urlopen(urllib.request.Request(url+'/api/chat',data=b'{}',headers=headers))
                self.assertEqual(cm.exception.code,403)
        finally:s.shutdown();s.server_close()
if __name__=='__main__':unittest.main()
