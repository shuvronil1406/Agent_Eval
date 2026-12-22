from analysis_block import *
from playwright.sync_api import sync_playwright
def validate_report(path,episodes):
    with sync_playwright() as w:
        b=w.chromium.launch(headless=True)
        errors=[]
        calls=[]
        for width in (390,1280):
            page=b.new_page(viewport={"width":width,"height":880})
            page.set_default_timeout(3500)
            page.context.set_offline(True)
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("request",lambda r:calls.append(r.url) if not r.url.startswith("file:") else None)
            page.goto(path.as_uri())
            check(page.locator("#outcomes tr").count()==11 and page.locator("#contrasts tr").count()==8,"tables")
            for l in ("L4","L1","L2","L0","L3"):
                page.get_by_role("button",name=l,exact=True).click()
                check(page.locator("article").count()==2,"pair")
                for i,cid in enumerate(["M4","M5"]):
                    r=next(x for x in episodes if x["config"]==cid and x["level"]==l)
                    panel=page.locator("article").nth(i)
                    check("Position "+str(r["position"]) in panel.text_content(),"order")
                    if r["status"]=="complete":
                        check(panel.locator("details").count()==r["steps"],"decisions")
                        panel.locator("summary").first.click()
                        check("visible_state" in panel.locator("pre").first.inner_text(),"public frame")
            page.close()
        b.close()
        check(not errors and not calls,"external or page error")
def verify():
    episodes=load("EPISODE_SUMMARIES.json")
    for e in load("SEALED_REPLAY.json"):
        check(digest(e["events"])==e["public_hash"],"export")
        folder=PRIVATE/f"ep{e['position']:02}"
        check((folder/"seal").read_text()==e["original_seal"] and port.recording(folder)==e["events"],"original")
    validate_report(ROOT/"PILOT_BLOCK_REPORT.html",episodes)
    print("Seals, public replay, offline mobile and desktop comparisons passed")
if __name__=="__main__":verify()


