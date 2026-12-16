"""Explicitly opted-in LiveAvatar LITE session lifecycle. No keys persisted."""
import json, re, threading, urllib.request, urllib.error
from urllib.parse import urlsplit

class LiveEngine:
    def __init__(self, opener):
        self.opener=opener; self.lock=threading.RLock(); self.active=None; self.deadline=None
    def call(self, path, method, headers, body=None):
        h={'Accept':'application/json','Content-Type':'application/json',**headers}
        req=urllib.request.Request('https://api.liveavatar.com/v1'+path, data=json.dumps(body).encode() if body is not None else None,headers=h,method=method)
        try:
            with self.opener.open(req,timeout=30) as r:
                raw=r.read(1024*1024); return json.loads(raw).get('data',{}) if raw else {}
        except (urllib.error.URLError,TimeoutError) as exc:
            raise ValueError('LiveAvatar request gagal'+(f' (HTTP {exc.code})' if isinstance(exc,urllib.error.HTTPError) else '')+'. Periksa akun/dashboard.') from None
    @staticmethod
    def key(d):
        key=d.get('key','')
        if not isinstance(key,str) or not key.strip() or len(key)>512 or any(ord(c)<33 or ord(c)>126 for c in key.strip()): raise ValueError('LiveAvatar API key diperlukan / tidak valid.')
        return key.strip()
    def check(self,d):
        # Read-only authenticated endpoint. Never echo credentials or response headers.
        result=self.call('/users/credits','GET',{'X-API-KEY':self.key(d)})
        if not isinstance(result,dict): return {'authenticated':True,'credits':{}}
        safe={k:v for k,v in result.items() if 'credit' in k.lower() and isinstance(v,(int,float)) and not isinstance(v,bool)}
        return {'authenticated':True,'credits':safe}
    def expire(self,session_id):
        try: self.stop({'id':session_id})
        except Exception: print('LiveAvatar auto-stop gagal; periksa dashboard dan coba Disconnect.')
    def start(self,d):
        if d.get('consent') is not True: raise ValueError('Izin streaming cloud dan penggunaan kredit diperlukan.')
        key=self.key(d); avatar=d.get('avatar',''); sandbox=d.get('sandbox',True) is True
        if not sandbox and d.get('regular_consent') is not True: raise ValueError('Sesi reguler dapat memakai kredit. Aktifkan izin terpisah.')
        if sandbox: avatar='dd73ea75-1218-4ef3-92ce-606d5f7fbc0a'
        if not isinstance(avatar,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',avatar): raise ValueError('LiveAvatar avatar ID diperlukan.')
        with self.lock:
            if self.active: raise ValueError('Sesi sebelumnya masih tercatat. Hentikan dahulu.')
            body={'mode':'LITE','avatar_id':avatar,'is_sandbox':sandbox}
            r=self.call('/sessions/token','POST',{'X-API-KEY':key},body)
            token=r['session_token']; self.active={'id':r['session_id'],'token':token}
            limit=55 if sandbox else 105
            self.deadline=threading.Timer(limit,self.expire,args=(r['session_id'],)); self.deadline.daemon=True; self.deadline.start()
            try:
                info=self.call('/sessions/start','POST',{'Authorization':'Bearer '+token})
                for field in ('livekit_url','ws_url'):
                    p=urlsplit(info[field])
                    if p.scheme!='wss' or not p.hostname or p.username or p.password: raise ValueError('URL WebSocket tidak valid.')
                return {'id':r['session_id'],'livekit_url':info['livekit_url'],'livekit_client_token':info['livekit_client_token'],'ws_url':info['ws_url'],'limit_seconds':limit}
            except Exception:
                try: self.stop({})
                except Exception: pass
                raise
    def stop(self,d):
        with self.lock:
            if not self.active: return {'stopped':True}
            if d.get('id') and d['id']!=self.active['id']: raise ValueError('ID sesi berbeda.')
            self.call('/sessions','DELETE',{'Authorization':'Bearer '+self.active['token']})
            self.active=None
            if self.deadline: self.deadline.cancel(); self.deadline=None
            return {'stopped':True}
