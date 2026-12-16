import unittest,base64,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from live_engine import LiveEngine
class LiveTests(unittest.TestCase):
    def setUp(self):self.engine=LiveEngine(None)
    def test_consent_before_network(self):
        with patch.object(self.engine,'call') as p:
            with self.assertRaises(ValueError):self.engine.start({'key':'key','avatar':'a'})
            p.assert_not_called()
    def test_lifecycle_and_sandbox(self):
        with patch.object(self.engine,'call',side_effect=[{'session_id':'id','session_token':'secret'},{'livekit_url':'wss://room.example','livekit_client_token':'client','ws_url':'wss://socket.example'},{}]) as p:
            r=self.engine.start({'key':'key','consent':True,'sandbox':True})
            self.assertEqual(r['id'],'id');self.assertNotIn('session_token',r);self.assertTrue(p.call_args_list[0].args[3]['is_sandbox']);self.assertEqual(p.call_args_list[0].args[3]['avatar_id'],'dd73ea75-1218-4ef3-92ce-606d5f7fbc0a')
            with self.assertRaises(ValueError):self.engine.start({'key':'key','consent':True,'avatar':'x'})
            with self.assertRaises(ValueError):self.engine.stop({'id':'wrong'})
            self.assertEqual(self.engine.stop({'id':'id'}),{'stopped':True});self.assertIsNone(self.engine.active)
            self.assertEqual(p.call_args_list[-1].args[1],'DELETE')
    def test_cleanup_bad_ws(self):
        with patch.object(self.engine,'call',side_effect=[{'session_id':'id','session_token':'secret'},{'livekit_url':'http://bad','ws_url':'wss://socket.example'},{}]) as p:
            with self.assertRaises(ValueError):self.engine.start({'key':'key','consent':True,'avatar':'x'})
            self.assertIsNone(self.engine.active);self.assertEqual(p.call_args.args[1],'DELETE')
    def test_stop_retry(self):
        self.engine.active={'id':'id','token':'secret'}
        with patch.object(self.engine,'call',side_effect=[ValueError('network'),{}]):
            with self.assertRaises(ValueError):self.engine.stop({})
            self.assertIsNotNone(self.engine.active);self.engine.stop({});self.assertIsNone(self.engine.active)
class NeuralTests(unittest.TestCase):
    def test_only_loopback(self):
        with patch.object(server,'request') as p:
            with self.assertRaises(ValueError):server.neural_render({'base':'https://example.org'})
            p.assert_not_called()
    def test_input_and_response(self):
        video=base64.b64encode(b'\x00\x00\x00\x18ftypmp42').decode();audio=base64.b64encode(b'RIFFabcdWAVE').decode()
        with patch.object(server,'request',return_value={'video_b64':video}) as p:
            self.assertEqual(server.neural_render({'video':video,'audio':audio}),{'video':video})
            self.assertEqual(p.call_args.args[0],'http://127.0.0.1:8000/');self.assertEqual(p.call_args.args[1]['audio_b64'],audio)
            self.assertEqual(len(p.call_args.args[1]['avatar_key']),32)
        with self.assertRaises(ValueError):server.neural_render({'video':video,'audio':'bad'})
    def test_health(self):
        with patch.object(server,'request',return_value={'ok':True,'device':'mps'}):self.assertEqual(server.neural_health({}),{'device':'mps'})
if __name__=='__main__':unittest.main()
