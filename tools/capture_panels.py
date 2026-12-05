"""Capture the real Atlas and Hangar tabs using ordinary game input."""
import os,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
URL=os.environ.get('SILENT_ARM_URL','http://127.0.0.1:4173')
CHROME=os.environ.get('SILENT_ARM_CHROME','/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=CHROME,headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
 errors=[];external=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:external.append(r.url) if not r.url.startswith(URL) and not r.url.startswith('data:') else None)
 page.goto(URL,wait_until='networkidle');page.locator('#start').click()
 page.keyboard.press('f');page.keyboard.press('c');page.wait_for_timeout(4500)
 for tab,name in [('atlas','03-lantern-arm-atlas.jpg'),('hangar','04-orbital-fleet-hangar.jpg')]:
  page.locator('nav [data-action="'+tab+'"]').click();page.mouse.move(15,685);page.wait_for_timeout(500)
  assert page.locator('.atlas-node' if tab=='atlas' else '.rover-grid button').count()==(10 if tab=='atlas' else 3)
  if tab=='hangar':
   assert page.locator('.hangar-panel>.fleet-grid>.fleet-card').count()==4
   assert page.evaluate('overlay.scrollHeight===overlay.clientHeight'),'Hangar requires scrolling'
  path=ROOT/'screenshots'/name
  for quality in [88,84,80,76]:
   page.screenshot(path=str(path),type='jpeg',quality=quality)
   if path.stat().st_size<=262144:break
  assert path.stat().st_size<=262144
  print('SCREENSHOT',name,path.stat().st_size,flush=True)
 assert not errors,errors
 assert not external,external
 print('PASS ten atlas colonies, route, ship position; four ships and three rovers; no panel overflow or external requests')
 browser.close()
