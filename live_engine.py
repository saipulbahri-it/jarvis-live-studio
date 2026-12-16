"""Explicitly opted-in LiveAvatar LITE session lifecycle. No keys persisted."""
import json, re, threading, urllib.request, urllib.error
from urllib.parse import urlsplit

class LiveEngine:
    def __init__(self, opener):
        self.opener=opener; self.lock=threading.RLock(); self.active=None
    def call(self, path, method, headers, body=None):
        h={'Accept':'application/json','Content-Type':'application/json',**headers}
        req=urllib.request.Request('https://api.liveavatar.com/v1/sessions'+path, data=json.dumps(body).encode() if body is not None else None,headers=h,method=method)
        try:
            with self.opener.open(req,timeout=30) as r:
                raw=r.read(1024*1024); return json.loads(raw).get('data',{}) if raw else {}
        except (urllib.error.URLError,TimeoutError) as exc:
            raise ValueError('LiveAvatar request gagal'+(f' (HTTP {exc.code})' if isinstance(exc,urllib.error.HTTPError) else '')+'. Periksa akun/dashboard.') from None
    def start(self,d):
        if d.get('consent') is not True: raise ValueError('Izin streaming cloud dan penggunaan kredit diperlukan.')
        key=d.get('key',''); avatar=d.get('avatar',''); sandbox=d.get('sandbox') is True
        if not isinstance(key,str) or not key.strip() or len(key)>512: raise ValueError('LiveAvatar API key diperlukan.')
        if sandbox: avatar='dd73ea75-1218-4ef3-92ce-606d5f7fbc0a'
        if not isinstance(avatar,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',avatar): raise ValueError('LiveAvatar avatar ID diperlukan.')
        with self.lock:
            if self.active: raise ValueError('Sesi sebelumnya masih tercatat. Hentikan dahulu.')
            body={'mode':'LITE','avatar_id':avatar,'is_sandbox':sandbox}
            r=self.call('/token','POST',{'X-API-KEY':key},body)
            token=r['session_token']; self.active={'id':r['session_id'],'token':token}
            try:
                info=self.call('/start','POST',{'Authorization':'Bearer '+token})
                for field in ('livekit_url','ws_url'):
                    p=urlsplit(info[field])
                    if p.scheme!='wss' or not p.hostname or p.username or p.password: raise ValueError('URL WebSocket tidak valid.')
                return {'id':r['session_id'],'livekit_url':info['livekit_url'],'livekit_client_token':info['livekit_client_token'],'ws_url':info['ws_url']}
            except Exception:
                try: self.stop({})
                except Exception: pass
                raise
    def stop(self,d):
        with self.lock:
            if not self.active: return {'stopped':True}
            if d.get('id') and d['id']!=self.active['id']: raise ValueError('ID sesi berbeda.')
            self.call('','DELETE',{'Authorization':'Bearer '+self.active['token']})
            self.active=None
            return {'stopped':True}
