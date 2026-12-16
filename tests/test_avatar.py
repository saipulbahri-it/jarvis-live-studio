import sys, unittest, base64
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
class AvatarTests(unittest.TestCase):
    def setUp(self): server.HEYGEN_JOBS.clear()
    def test_requires_consent(self):
        with patch.object(server,'heygen_request') as mock:
            with self.assertRaises(ValueError): server.avatar_start({'text':'halo','voice':'v','portrait':'default'})
            mock.assert_not_called()
    def test_start_uses_portrait_and_voice(self):
        with patch.object(server,'heygen_request',return_value={'video_id':'job123','status':'waiting'}) as mock:
            out=server.avatar_start({'consent':True,'text':'halo','voice':'v','key':'session-key','portrait':'default'})
            self.assertEqual(out,{'id':'job123','status':'waiting'})
            path,key,body=mock.call_args.args; self.assertEqual(path,''); self.assertEqual(key,'session-key'); self.assertEqual(body['script'],'halo'); self.assertEqual(body['voice_id'],'v');self.assertEqual(body['aspect_ratio'],'9:16');self.assertTrue(base64.b64decode(body['image']['data']).startswith(b'\xff\xd8'))
            self.assertNotIn('session-key',str(server.HEYGEN_JOBS))
    def test_invalid_photo(self):
        with patch.object(server,'heygen_request') as mock:
            with self.assertRaises(ValueError):server.avatar_start({'consent':True,'text':'halo','voice':'v','portrait':'data:image/jpeg;base64,YWJj'})
            mock.assert_not_called()
    def test_status_and_url(self):
        server.HEYGEN_JOBS['job123']=True
        with patch.object(server,'heygen_request',return_value={'status':'completed','video_url':'https://files.example.test/avatar.mp4'}) as mock:
            self.assertEqual(server.avatar_status({'id':'job123','key':'k'}),{'status':'completed','url':'https://files.example.test/avatar.mp4'});mock.assert_called_once_with('/job123','k')
        with patch.object(server,'heygen_request',return_value={'status':'completed','video_url':'file:///tmp/abc'}):
            with self.assertRaises(ValueError):server.avatar_status({'id':'job123','key':'k'})
    def test_unknown_job_no_request(self):
        with patch.object(server,'heygen_request') as mock:
            with self.assertRaises(ValueError):server.avatar_status({'id':'unknown','key':'k'})
            mock.assert_not_called()
if __name__=='__main__':unittest.main()
