import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':900})
    pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file://'+sys.argv[1], wait_until='load')
    pg.wait_for_timeout(300)
    pg.evaluate("""()=>{const t=document.querySelector('[data-trilha-inv]'); t.style.scrollBehavior='auto'; t.scrollLeft=t.scrollWidth; const ps=t.querySelectorAll('.parada'); ps[ps.length-1].scrollIntoView({block:'start'}); window.scrollBy(0,-120); document.querySelectorAll('[style*=opacity]').forEach(e=>e.style.opacity=1); window.scrollBy(0,0)}""")
    pg.wait_for_timeout(200)
    pg.screenshot(path=sys.argv[2], full_page=False)
    b.close()
