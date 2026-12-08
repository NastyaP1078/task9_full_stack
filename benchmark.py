from playwright.sync_api import sync_playwright
from pathlib import Path
import csv, threading, http.server, functools
p=Path(__file__).resolve().parent
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(p)));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); print(b.version,flush=True)
 def measure(n,trial,mode):
  page=b.new_page(viewport={'width':390,'height':844}); c=page.context.new_cdp_session(page); c.send('Network.enable'); c.send('Network.setCacheDisabled',{'cacheDisabled':True}); c.send('Network.emulateNetworkConditions',{'offline':False,'latency':400,'downloadThroughput':50000,'uploadThroughput':50000,'connectionType':'cellular3g'})
  page.goto(f'http://127.0.0.1:{server.server_port}/{mode}.html?n={n}',wait_until='domcontentloaded');page.wait_for_function('window.result !== undefined',timeout=60000); r=page.evaluate('window.result');page.close();return [n,(p/'data'/f'{n}.json').stat().st_size,mode,trial,round(r['ms'],1)]
 with (p/'results.csv').open('w',newline='') as f:
  out=csv.writer(f);out.writerow(['n','bytes','mode','trial','ms'])
  for n in [10,50,100,200]:
   for trial in range(1,4):
    for mode in (['native','jquery'] if trial%2 else ['jquery','native']):
     r=measure(n,trial,mode);out.writerow(r);f.flush();print(r,flush=True)
 b.close()
