from playwright.sync_api import sync_playwright
import sys, os
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765/'
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--no-sandbox'], executable_path=os.getenv('OCI_CHROMIUM') or None)
 page=browser.new_page(viewport={'width':1440,'height':1000})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(url,wait_until='domcontentloaded')
 page.wait_for_selector('.bar')
 assert 0 < page.locator('.bar').count() <= 20
 assert 'OCI research score' in page.locator('.panel-head h2').first.inner_text()
 page.locator('#metric').select_option('recent')
 assert page.locator('.bar-label').filter(has_text='DeepSeek V4.1 Flash 1214').count()==1
 page.locator('#metric').select_option('knowledge')
 assert page.locator('.bar-label').filter(has_text='GPT-6.3 Astra').count()==1
 page.locator('#metric').select_option('headline')
 assert page.locator('h1').inner_text().startswith('AI model intelligence')
 page.screenshot(path='/tmp/oci-desktop.png',full_page=False)
 page.locator('#metric').select_option('terminal-41')
 assert 'Terminal-Bench' in page.locator('.panel-head h2').first.inner_text()
 page.locator('#protocol').select_option('harbor-board-Claude Code-max')
 assert page.locator('.bar').count()>1
 page.locator('.bar').first.click()
 assert page.locator('dialog').is_visible()
 page.locator('#close-dialog').click()
 page.locator('[data-select]').first.check()
 page.locator('[data-select]').nth(1).check()
 page.locator('#goCompare').click()
 page.wait_for_url('**/#compare')
 page.get_by_role('heading', name='Matched benchmark comparison').wait_for()
 page.locator('#nav a[href="#custom"]').click()
 page.wait_for_selector('[data-weight]')
 page.locator('[data-preset="coding"]').click()
 assert '40.0%' in page.locator('#w-coding').inner_text()
 page.locator('#nav a[href="#benchmarks"]').click()
 page.locator('#coreOnly').wait_for()
 page.locator('#coreOnly').click()
 assert page.locator('.mini-card').count()==20
 for h, heading in [('leaderboard','Model leaderboard'),('progress','Progress over time'),('efficiency','Efficiency & cost'),('local','Local model explorer'),('methodology','Transparent methodology'),('data','Open data & contributions')]:
  page.locator(f'#nav a[href="#{h}"]').click()
  page.get_by_role('heading', name=heading, exact=True).wait_for()
  assert page.locator('main h1').inner_text()==heading, h
 page.locator('#language').click()
 assert page.locator('html').get_attribute('dir')=='rtl'
 page.locator('#theme').click()
 assert page.locator('html').get_attribute('data-theme')=='dark'
 page.locator('#nav a[href="#overview"]').click()
 page.wait_for_selector('.bar')
 page.screenshot(path='/tmp/oci-he-dark.png',full_page=False)
 mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1)
 mobile.goto(url);mobile.wait_for_selector('.bar')
 mobile.screenshot(path='/tmp/oci-mobile.png',full_page=False)
 assert mobile.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1')
 assert not errors,errors
 browser.close()
 print('All UI smoke checks passed.')
