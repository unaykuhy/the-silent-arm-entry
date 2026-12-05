"""Measure the live flight deck and validate three rover drives with ordinary input."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright

URL=os.environ.get('SILENT_ARM_URL','http://127.0.0.1:4173')
CHROME=os.environ.get('SILENT_ARM_CHROME','/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')

with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=CHROME,headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
 errors=[]; external=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 page.on('request',lambda r:external.append(r.url) if not r.url.startswith(URL+'/') and not r.url.startswith('data:') else None)
 def wait_text(selector,text):
  page.wait_for_function('([s,t])=>document.querySelector(s)?.textContent.includes(t)',arg=[selector,text],timeout=30000)
 def click(action):page.locator('[data-action="'+action+'"]').last.click()
 def snapshot():
  page.keyboard.press('Escape');wait_text('#overlay','paused')
  result=page.evaluate("JSON.parse(localStorage.getItem('silent-arm-flight-v1'))")
  click('close');return result
 page.goto(URL,wait_until='networkidle');page.locator('#start').click()
 page.wait_for_function("document.querySelector('#titleScreen').classList.contains('hidden')")
 page.wait_for_timeout(4000)
 performance=page.evaluate("""()=>new Promise(resolve=>{
  const intervals=[];let start,last;
  function sample(t){if(start===undefined)start=t;if(last!==undefined)intervals.push(t-last);last=t;
   if(t-start<6000){requestAnimationFrame(sample);return;}
   const c=document.querySelector('#space'),g=c.getContext('webgl'),e=g.getExtension('WEBGL_debug_renderer_info');
   intervals.sort((a,b)=>a-b);resolve({fps:Math.round(10000*intervals.length/(t-start))/10,medianMs:Math.round(intervals[Math.floor(intervals.length*.5)]*10)/10,p95Ms:Math.round(intervals[Math.floor(intervals.length*.95)]*10)/10,renderWidth:c.width,renderHeight:c.height,renderer:e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)});
  }requestAnimationFrame(sample);
 })""")
 print('PERFORMANCE',json.dumps(performance),flush=True)
 page.keyboard.press('c')
 page.wait_for_function("parseInt(document.querySelector('#distance').textContent.match(/(\\d+) m/)[1])<160",timeout=45000)
 results=[]
 for rover in ['strider','skimmer','burrower']:
  page.keyboard.press('e');wait_text('#overlay','Welcome back');click('hangar')
  page.locator('[data-rover="'+rover+'"]').click();click('close')
  page.keyboard.press('e');wait_text('#overlay','Welcome back');click('deploy');wait_text('#vessel',rover.upper())
  page.keyboard.down('w');page.wait_for_timeout(1200)
  page.keyboard.down('a');page.wait_for_timeout(400)
  if rover=='skimmer':page.keyboard.down('Space');page.wait_for_timeout(500);page.keyboard.up('Space')
  speed=int(page.locator('#speed').inner_text())
  page.keyboard.up('a');page.keyboard.up('w')
  assert speed>0,(rover,speed)
  page.screenshot(path='/tmp/the-silent-arm-'+rover+'-drive.jpg',type='jpeg',quality=90)
  moving=snapshot()
  assert moving['roving'] and moving['roverPhase']>0
  assert abs(moving['yaw'])>.1
  if rover=='strider':assert moving['p'][1]>-5.9 and moving['roverLateral']==0
  if rover=='skimmer':assert moving['p'][1]>-5.4 and moving['roverLateral']>0 and speed>27
  if rover=='burrower':
   page.wait_for_function("+document.querySelector('#speed').textContent<2")
   page.keyboard.down('f');page.wait_for_timeout(2500)
   assert 'CORE DRILL' in page.locator('#flightMode').inner_text()
   page.screenshot(path='/tmp/the-silent-arm-burrower-drill.jpg',type='jpeg',quality=90)
   wait_text('#toast','CORE SAMPLE SECURED');page.keyboard.up('f')
   core=snapshot();assert str(core['system'])+':core' in core['salvaged'] and core['ore']==1
  results.append({'rover':rover,'speedMetersPerSecond':speed,'position':moving['p'],'yaw':moving['yaw'],'gaitPhase':moving['roverPhase'],'lateralDrift':moving['roverLateral']})
  page.keyboard.press('e');wait_text('#vessel','WREN')
 assert not errors,errors
 assert not external,external
 assert page.evaluate("document.querySelector('#space').getContext('webgl').getError()") == 0
 print('PASS distinct tripod gait, inertial altitude-trim hover, differential tracks and core drill',json.dumps(results),flush=True)
 print('PASS zero external requests and browser/WebGL errors',flush=True)
 browser.close()
