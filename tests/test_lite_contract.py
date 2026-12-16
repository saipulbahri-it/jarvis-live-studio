import io,json,sys,unittest
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from live_engine import LiveEngine
class LiteContract(unittest.TestCase):
    def setUp(self):
        self.opener=Mock();self.engine=LiveEngine(self.opener)
    def responses(self,*items):
        self.opener.open.side_effect=[io.BytesIO(json.dumps({'data':item}).encode()) for item in items]
    def test_credit_read_only(self):
        self.responses({'remaining_credits':10,'private':'never-return'})
        self.assertEqual(self.engine.check({'key':'test'}),{'authenticated':True,'credits':{'remaining_credits':10}})
        req=self.opener.open.call_args.args[0]
        self.assertEqual((req.full_url,req.get_method(),req.data),('https://api.liveavatar.com/v1/users/credits','GET',None))
        self.assertEqual(req.get_header('X-api-key'),'test')
    def test_no_regular_without_consent(self):
        with self.assertRaises(ValueError): self.engine.start({'key':'test','avatar':'a','sandbox':False,'consent':True})
        self.opener.open.assert_not_called()
    def test_default_sandbox_http_contract_and_expiry(self):
        self.responses({'session_id':'test-id','session_token':'token-secret'},{'livekit_url':'wss://room.example','livekit_client_token':'client','ws_url':'wss://socket.example'}, {})
        with patch('live_engine.threading.Timer') as timer:
            info=self.engine.start({'key':'test','consent':True,'avatar':'daniel'})
            token,start=[c.args[0] for c in self.opener.open.call_args_list]
            self.assertEqual(token.full_url,'https://api.liveavatar.com/v1/sessions/token')
            self.assertEqual(json.loads(token.data),{'mode':'LITE','avatar_id':'dd73ea75-1218-4ef3-92ce-606d5f7fbc0a','is_sandbox':True})
            self.assertEqual(start.full_url,'https://api.liveavatar.com/v1/sessions/start')
            self.assertEqual(start.get_header('Authorization'),'Bearer token-secret')
            self.assertNotIn('token-secret',json.dumps(info))
            self.assertEqual(info['limit_seconds'],55)
            timer.assert_called_once();self.assertEqual(timer.call_args.args[0],55)
            self.engine.expire('test-id');stop=self.opener.open.call_args.args[0]
            self.assertEqual((stop.full_url,stop.get_method()),('https://api.liveavatar.com/v1/sessions','DELETE'))
            self.assertIsNone(self.engine.active);timer.return_value.cancel.assert_called_once()
    def test_regular_limit(self):
        self.responses({'session_id':'test-id','session_token':'token-secret'},{'livekit_url':'wss://room.example','livekit_client_token':'client','ws_url':'wss://socket.example'}, {})
        with patch('live_engine.threading.Timer'):
            info=self.engine.start({'key':'test','consent':True,'sandbox':False,'regular_consent':True,'avatar':'daniel'})
            self.assertEqual(info['limit_seconds'],105);self.assertEqual(json.loads(self.opener.open.call_args_list[0].args[0].data)['avatar_id'],'daniel');self.engine.stop({})
    def test_bad_key_no_network(self):
        with self.assertRaises(ValueError): self.engine.check({'key':'bad\nkey'})
        self.opener.open.assert_not_called()
if __name__=='__main__':unittest.main()
