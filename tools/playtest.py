"""Real input-only Chromium playthrough. No scene setters, injected state, or screenshot modes."""
import os,re,time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
CHROME=os.environ.get('SILENT_ARM_CHROME','/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')
URL=os.environ.get('SILENT_ARM_URL','http://127.0.0.1:4173')
SHOTS=ROOT/'screenshots'
SHOTS.mkdir(exist_ok=True)

def play():
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=CHROME,headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader'])
  page=browser.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
  errors=[];external=[]
  page.on('pageerror',lambda e:(errors.append(str(e)),print('BROWSER_ERROR',str(e),flush=True)))
  page.on('request',lambda r:external.append(r.url) if not r.url.startswith(URL) and not r.url.startswith('data:') else None)
  page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  def click(action):page.locator('[data-action="'+action+'"]').last.click()
  def wait_text(selector,text,timeout=60000):
   try:page.wait_for_function('([s,t])=>document.querySelector(s)?.textContent.includes(t)',arg=[selector,text],timeout=timeout)
   except Exception:
    print('WAIT_FAILED',selector,text,page.locator('#vessel').inner_text(),page.locator('#flightMode').inner_text(),errors,flush=True)
    page.screenshot(path='/var/tmp/silent-arm-playtest-failure.jpg',type='jpeg',quality=85)
    print('RECORDER',page.evaluate("localStorage.getItem('silent-arm-flight-v1')"),flush=True)
    raise
  def distance():return int(re.search(r'/ (\d+) m',page.locator('#distance').inner_text()).group(1))
  def until_distance(n,timeout=90):
   end=time.monotonic()+timeout
   while time.monotonic()<end:
    if distance()<n:return
    page.wait_for_timeout(300)
   raise AssertionError('Approach failed: '+str(distance()))
  def shot(name):
   page.keyboard.down('w');page.wait_for_function("+document.querySelector('#speed').textContent>15");page.mouse.move(970,684);page.wait_for_timeout(150)
   path=SHOTS/name
   for quality in [88,84,80,76]:
    page.screenshot(path=str(path),type='jpeg',quality=quality)
    if path.stat().st_size<=262144:break
   assert path.stat().st_size<=262144
   page.keyboard.up('w')
   print('SCREENSHOT',name,path.stat().st_size,'speed',page.locator('#speed').inner_text(),flush=True)
  def scan():
   page.keyboard.press('r');wait_text('#scanState','CATALOGUED')
  def dock():
   if distance()>165:page.keyboard.press('c');until_distance(160)
   page.keyboard.press('e');wait_text('#overlay','Welcome back')
  def jump(i):
   click('atlas');page.locator('[data-world="'+str(i)+'"]').click();page.locator('[data-jump="'+str(i)+'"]').click();wait_text('#systemName',['Kilnmoon','Lowlight Deep','Dawnline'][i]);assert page.locator('nav [data-action="flight"]').evaluate("b=>b.classList.contains('nav-active')")
  page.goto(URL,wait_until='networkidle');page.locator('#start').click();wait_text('#missionTask','coolant')
  assert page.locator('#titleScreen').get_attribute('class')=='hidden'
  page.keyboard.press('f');wait_text('#toast','One free repair')
  page.keyboard.press('f');wait_text('#toast','used this voyage')
  page.keyboard.press('c');until_distance(330)
  page.keyboard.press('r');wait_text('#scanState','CATALOGUED')
  page.keyboard.press('r');page.wait_for_timeout(600)
  shot('01-kilnmoon-first-contact.jpg')
  dock();click('deliver');wait_text('#missionState','ONLINE')
  click('service');click('hangar');page.locator('[data-ship="squall"]').click();wait_text('#vessel','SQUALL')
  click('close');page.keyboard.press('f');wait_text('#toast','fifteen seconds')
  print('PASS kilnmoon delivery, scan, service, Squall certification and ability',flush=True)
  jump(1);page.keyboard.press('c');until_distance(300);scan()
  shot('02-lowlight-photon-survey.jpg')
  dock();click('puzzle')
  for i in range(3):page.locator('[data-freq="'+str(i)+'"]').click()
  click('align');wait_text('#missionState','ONLINE')
  click('hangar');page.locator('[data-ship="anvil"]').click();wait_text('#vessel','ANVIL');click('close')
  print('PASS Lowlight scan, photon alignment, Anvil certification',flush=True)
  jump(2);page.keyboard.press('c');until_distance(240);scan();dock();click('puzzle')
  click('align');wait_text('#puzzleFeedback','mismatch')
  for i,n in enumerate([2,4,1]):
   for j in range(n):page.locator('[data-freq="'+str(i)+'"]').click()
  click('align');wait_text('#overlay','The Arm answers')
  page.locator('[data-ending="Keep the Lanterns"]').click();wait_text('#overlay','Keep the Lanterns');click('close')
  assert page.locator('#relays').inner_text()=='3 / 3'
  page.keyboard.press('e');wait_text('#overlay','Welcome back');click('hangar');page.locator('[data-ship="argus"]').click();wait_text('#vessel','ARGUS');click('close')
  page.keyboard.press('r');page.wait_for_timeout(500)
  # Submission shot 03 is captured from the real Atlas tab by capture_panels.py.
  page.keyboard.press('e');wait_text('#overlay','Welcome back');click('deploy');wait_text('#flightMode','ROVER')
  page.keyboard.down('w');page.wait_for_timeout(800);page.keyboard.up('w');page.keyboard.press('r');page.wait_for_timeout(500)
  # Submission shot 04 is the real Hangar tab; rover play remains verified here.
  page.reload(wait_until='networkidle');page.locator('[data-action="continue"]').click();wait_text('#flightMode','ROVER')
  page.keyboard.press('e');wait_text('#vessel','ARGUS')
  for rover in ['skimmer','burrower']:
   page.keyboard.press('e');wait_text('#overlay','Welcome back');click('hangar')
   page.locator('[data-rover="'+rover+'"]').click();click('close')
   page.keyboard.press('e');wait_text('#overlay','Welcome back');click('deploy');wait_text('#vessel',rover.upper())
   page.keyboard.press('e');wait_text('#vessel','ARGUS')
  page.keyboard.press('Escape');wait_text('#overlay','paused');click('close')
  page.reload(wait_until='networkidle');page.locator('[data-action="continue"]').click();wait_text('#relays','3 / 3');wait_text('#vessel','ARGUS')
  assert not external,'External requests: '+str(external)
  assert not errors,'Browser errors: '+str(errors)
  assert page.evaluate("document.querySelector('#space').getContext('webgl').getError()") == 0
  print('PASS Dawnline mismatch and solution, ending, four ships, three rovers, pause, ship/rover save/resume, zero external requests, zero browser/WebGL errors',flush=True)
  browser.close()

if __name__=='__main__':play()
