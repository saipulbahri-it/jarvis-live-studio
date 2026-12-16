"""Read-only by default; optional explicit sandbox lifecycle test (no media)."""
import getpass,json
from server import OPENER
from live_engine import LiveEngine

def main():
    engine=LiveEngine(OPENER)
    key=getpass.getpass('LiveAvatar API key (input hidden, not saved): ')
    try:
        result=engine.check({'key':key}); print('API authenticated:',json.dumps(result['credits']))
        if input('Start one Sandbox session and immediately stop? Type SANDBOX: ').strip()!='SANDBOX': return
        info=engine.start({'key':key,'consent':True,'sandbox':True});print('Sandbox session started; WebRTC/WS credentials returned (not displayed).')
        engine.stop({'id':info['id']});print('Sandbox stop accepted. No video/audio test performed.')
        print('Credits after:',json.dumps(engine.check({'key':key})['credits']))
    except Exception as exc:
        print('Test failed:',str(exc) if isinstance(exc,ValueError) else type(exc).__name__)
    finally:
        if engine.active:
            try: engine.stop({});print('Cleanup accepted.')
            except Exception: print('Cleanup failed. Check LiveAvatar dashboard and stop session manually.')
if __name__=='__main__': main()
