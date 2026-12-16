"""Optional Mac chat bridge. Only for your own authorized LIVE; no credentials.
Requires TikTokLive and websockets (separate install). No automatic reconnect.
"""
import argparse, asyncio, json, re

async def run(username, port, demo=False):
    from websockets.asyncio.server import serve
    peers=set(); status='waiting for stream'
    async def handler(ws):
        peers.add(ws)
        try:
            await ws.send(json.dumps({'event':'bridge_status','data':{'status':status}}))
            await ws.wait_closed()
        finally: peers.discard(ws)
    async def emit(event,data):
        packet=json.dumps({'event':event,'data':data},ensure_ascii=False)
        await asyncio.gather(*(p.send(packet) for p in tuple(peers)),return_exceptions=True)
    async def set_status(value):
        nonlocal status
        status=value; print(value,flush=True); await emit('bridge_status',{'status':value})
    async with serve(handler,'127.0.0.1',port,origins=['http://127.0.0.1:8765','http://localhost:8765'],max_size=1024,max_queue=4):
        print(f'Jarvis chat bridge ws://127.0.0.1:{port}/',flush=True)
        if demo:
            await set_status('simulation')
            while True:
                await asyncio.sleep(10)
                await emit('chat',{'uniqueId':'demo_viewer','comment':'Tes komentar dari bridge Mac','simulation':True})
        else:
            from TikTokLive import TikTokLiveClient
            from TikTokLive.events import ConnectEvent, CommentEvent
            client=TikTokLiveClient(unique_id='@'+username)
            @client.on(ConnectEvent)
            async def on_connect(event): await set_status('connected')
            @client.on(CommentEvent)
            async def on_comment(event):
                user=event.user
                await emit('chat',{'uniqueId':str(getattr(user,'unique_id','viewer'))[:80], 'comment':str(event.comment)[:500], 'msgId':str(getattr(event,'msg_id','') or '')})
            try: await client.connect()
            except Exception as exc: await set_status('disconnected: '+type(exc).__name__)
            else: await set_status('disconnected: LIVE ended')
            # Keep status available until Ctrl+C; do not reconnect automatically.
            await asyncio.Future()

def main():
    p=argparse.ArgumentParser();p.add_argument('username',nargs='?',default='');p.add_argument('--port',type=int,default=21213);p.add_argument('--demo',action='store_true');a=p.parse_args();u=a.username.lstrip('@')
    if not a.demo and not re.fullmatch(r'[A-Za-z0-9_.]{1,32}',u): p.error('Enter your own TikTok username, or --demo')
    try: asyncio.run(run(u,a.port,a.demo))
    except KeyboardInterrupt: pass
    except ImportError: p.error('Install optional requirements: pip install -r requirements-chat.txt')
if __name__=='__main__':main()
