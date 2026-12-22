from analysis_block import *
from playwright.sync_api import sync_playwright
def check_page(path,data):
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        for w in (390,1280):
            p=b.new_page(viewport=dict(width=w,height=860))
            p.set_default_timeout(6000)
            p.context.set_offline(True)
            p.on("request",lambda r:errors.append(r.url) if not r.url.startswith("file:") else None)
            p.on("pageerror",lambda e:errors.append(str(e)))
            p.goto(path.as_uri())
            check(p.locator("#out tbody tr").count()==240 and p.locator("#pairs tbody tr").count()==168 and not errors,str(errors))
            check(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),'overflow')
            for k,v,n in [('dimension','A',40),('scenario','A3',40),('variant','2',10),('config','M4',5),('level','L3',1)]:
                p.select_option('#'+k,v)
                check(p.locator('#out tbody tr').count()==n,k)
            p.locator('#out button').click()
            p.click('#compareLevel')
            check('L0' in p.locator('article').first.inner_text() and 'L4' in p.locator('article').last.inner_text(),'level')
            p.click('#mode')
            check('M4' in p.locator('article').first.inner_text() and 'M5' in p.locator('article').last.inner_text(),'mode')
            p.evaluate("""()=>{for(let r of D){select(r.position,r.position);if(!r.frames.length)continue;$('step').value=r.frames.length;draw();if(!document.querySelector('article').textContent.includes(r.frames.at(-1).visible_state))throw Error('end '+r.position)}}""")
            p.close()
        b.close()
    check(not errors,str(errors))
if __name__=="__main__":
    check_page(ROOT/"PILOT_REPORT.html",project())
    print("Offline Chromium 390 and 1280 px, filters, 168 comparisons, synchronized controls and end steps passed")
