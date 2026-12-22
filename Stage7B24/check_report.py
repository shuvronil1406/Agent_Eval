from analysis_block import *
from playwright.sync_api import sync_playwright
def check_page(path,data):
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        for w in (390,1280):
            p=b.new_page(viewport=dict(width=w,height=860))
            p.set_default_timeout(3500)
            p.context.set_offline(True)
            p.on("request",lambda r:errors.append(r.url) if not r.url.startswith("file:") else None)
            p.on("pageerror",lambda e:errors.append(str(e)))
            p.goto(path.as_uri())
            check(p.locator("#out tbody tr").count()==40 and p.locator("#pairs tbody tr").count()==28 and not errors,str(errors))
            check(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),"overflow")
            for signal in ("C1-2","C1-3","C1-4"):
                p.select_option("#signal",signal)
                check(p.locator("#loss tbody tr").count()==10,"loss coverage")
                if signal!="C1-4":check(p.locator("#loss tbody tr").filter(has_text="#reset").count()==10,"loss actions")
            for i in range(1,5):
                p.select_option("#v",f"C1-{i}")
                check(p.locator("#out tbody tr").count()==10,"filter")
                for j in range(5):
                    p.select_option("#pick",f"C1-{i} L{j}")
                    pair=sorted([r for r in data if r["task"]==f"C1-{i}" and r["level"]==f"L{j}"],key=lambda r:r["config"])
                    for index,r in enumerate(pair):
                        panel=p.locator("article").nth(index)
                        check("Position "+str(r["position"]) in panel.text_content(),"sync")
                        if r["frames"]:
                            panel.locator("summary").first.click()
                            check(json.loads(panel.locator("details pre").first.inner_text())["history"]==r["frames"][0]["history"],"observation")
                    if any(x["frames"] for x in pair):
                        p.locator("#steps button").last.click()
                        check(p.locator("#steps .active").inner_text()==str(max(len(x["frames"]) for x in pair)),"end")
            p.select_option("#c","M4")
            p.select_option("#l","L1")
            check(p.locator("#out tbody tr").count()==1,"filters")
            p.click("#clear")
            check(p.locator("#out tbody tr").count()==40,"reset")
            p.close()
        b.close()
    check(not errors,str(errors))
if __name__=="__main__":
    check_page(ROOT/"C1_BEHAVIORAL_REPORT.html",project())
    print("Offline Chromium 390 and 1280 px, 20 synchronized pairs, 28 contrasts, filters and end steps passed")

