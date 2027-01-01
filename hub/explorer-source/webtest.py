from playwright.sync_api import sync_playwright
from pathlib import Path
import http.server,threading,functools
import os
dist=Path(__file__).resolve().parent.parent/'space'
Path('proof').mkdir(exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def run():
 with sync_playwright()as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROME_BIN'),headless=True,args=['--disable-dev-shm-usage'])
  page=browser.new_page(viewport={'width':1350,'height':940},device_scale_factor=1)
  error=[];page.on('pageerror',lambda e:error.append(str(e)));page.on('console',lambda m:error.append(m.text) if m.type=='error' and '404' not in m.text else None)
  page.goto('http://127.0.0.1:%d/'%sv.server_port);page.wait_for_timeout(240)
  page.screenshot(path='proof/demo.png',full_page=True)
  page.locator('#explore').click();page.locator('#dataTab').click()
  page.locator('#plot').focus();page.keyboard.press("ArrowRight");page.mouse.move(350,400);page.mouse.down();page.mouse.move(420,430);page.mouse.up()
  for tag in ['reset','zoomIn','zoomOut','flat','flat','quizBtn','quizBtn']:page.locator('#'+tag).click()
  with page.expect_download(timeout=3000) as info:page.locator('#export').click()
  print(info.value.suggested_filename,len(info.value.path().read_bytes()),flush=True)
  for mob in [False,True]:
   if mob:page.set_viewport_size({'width':390,'height':850});page.locator('#lang').click()
   for i,n in enumerate([1,2,2,3,5,5]):
    page.locator('#menu button').nth(i).click()
    for j in range(n):
     page.locator('#modes button').nth(j).click()
     assert page.locator('#data tbody tr').count()>0
     if page.evaluate('document.body.scrollWidth>innerWidth+1'):error.append(('overflow',mob,i,j))
     if (i,j)in [(0,0),(3,0),(3,1),(3,2),(4,3),(5,4)]:page.screenshot(path=f'proof/site{mob}{i}{j}.png',full_page=True)
     for k in range(page.locator('#controls button').count()):
      page.locator('#controls button').nth(k).click()
     for tag in ['flat','flat']:page.locator('#'+tag).click()
     page.locator('#legend button').first.click();page.locator('#reset').click()
    print(mob,i,'ok',flush=True)
   page.locator('#next').click()
  page.goto(dist.joinpath('index.html').as_uri()+'#fig=4&mode=0&option=1');assert page.locator('#metric').text_content().startswith('84')
  print('errors',error,flush=True);browser.close();assert not error
if __name__=='__main__':
 with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(dist)))as sv:
  threading.Thread(target=sv.serve_forever,daemon=True).start()
  try:run()
  finally:sv.shutdown()
