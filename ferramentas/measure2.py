import sys
from playwright.sync_api import sync_playwright
path=sys.argv[1]; css=open(sys.argv[2]).read() if len(sys.argv)>2 and sys.argv[2] else ''
vh=int(sys.argv[3]) if len(sys.argv)>3 else 657
shot=sys.argv[4] if len(sys.argv)>4 else None
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1366,'height':vh})
    pg.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
    pg.goto('file://'+path, wait_until='load')
    if css: pg.add_style_tag(content=css)
    pg.wait_for_timeout(300)
    hs=pg.evaluate("""() => Array.from(document.querySelector('main').children).map((e,i) => i+':'+Math.round(e.getBoundingClientRect().height))""")
    print(vh, ' '.join(hs))
    if shot: pg.screenshot(path=shot, full_page=True)
    b.close()
