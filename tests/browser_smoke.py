from playwright.sync_api import sync_playwright
import threading,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
s=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=s.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  page=b.new_page(viewport={'width':1440,'height':1050}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{s.server_port}/',timeout=10000);page.wait_for_timeout(1000)
  assert page.locator('#avatarMode').count()==1,page.title()
  page.select_option('#avatarMode','live');assert page.locator('#liveControls').is_visible()
  page.select_option('#avatarMode','neural');assert page.locator('#neuralControls').is_visible()
  page.locator('[data-page=settings]').click();page.locator('#m1Lite').click();assert page.locator('#model').input_value()=='gemma3:1b'
  page.locator('[data-page=studio]').click();page.locator('#demoBtn').click();assert page.locator('#count').inner_text()=='1'
  page.select_option('#avatarMode','live');page.screenshot(path='jarvis-preview.png',full_page=True)
  page.locator('#stopAll').click();assert page.locator('#runStatus').inner_text()=='STOPPED'
  assert not errors,errors
  print('BROWSER SMOKE PASS')
  b.close()
finally:s.shutdown();s.server_close()
