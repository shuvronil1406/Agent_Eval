"""Read-only verification. No imports from execution directories or account access."""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
results = root / "PrincipalResults"
q = results / "qwen3.5-35b-a3b"

def require(condition, key):
    if not condition:
        raise SystemExit("Verification failed: " + str(key))

def obj(path):
    return json.loads(path.read_bytes())

def rows(path):
    return list(csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines()))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_file(path, expected):
    require(path.is_file() and not path.is_symlink(), path.name)
    require(digest(path) == expected, path.relative_to(root))

def main():
    published = obj(root / "handover/inventory.json")
    for name, expected in published.items():
        check_file(root / name, expected)
    for path in [results / "SHA256.json", *results.glob("*/SHA256.json")]:
        data = obj(path)
        for name, expected in data.get("files", data).items():
            check_file(path.parent / name, expected)
    exclusions=obj(root / "handover/exclusions.json")
    for f in root.glob("*/INTEGRATION*MANIFEST.json"):
        for k, h in obj(f)["files"].items():
            path = (root if f.parent.name == "Stage6A" else f.parent) / k
            rel = path.relative_to(root).as_posix()
            if rel in exclusions:
                require(exclusions[rel]["sha256"]==h,rel)
                continue
            check_file(path, h)
    check_file(root / "Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json", "18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b")
    schedule = rows(root / "QwenResume591/SCHEDULE.csv")
    episodes = [json.loads(x) for x in (q / "EPISODES.jsonl").read_bytes().splitlines()]
    refs = obj(q / "TRACE_REFERENCES.json")["verified"]
    manifest = obj(q / "RUN_MANIFEST.json")
    require(manifest["state"] == "closed" and refs == manifest["seals"], "closed trace references")
    require(len(schedule) == len(episodes) == len(refs) == 720, "trial size")
    keys = set()
    by_id = {}
    for s, e, ref in zip(schedule, episodes, refs):
        key = (s["task"], s["config_id"], s["level"], s["repetition"])
        require(key not in keys and key[-1] == "1", key)
        keys.add(key)
        require(e["episode_id"] == s["episode_id"] == ref["episode_id"], key)
        require(all(str(e[k]) == s[k] for k in ("task","config_id","level","repetition","split","seed","realization","config_hash")), key)
        require(sum(bool(x["dispatched"]) for x in e["frames"]) == ref["steps"], key)
        by_id[s["episode_id"]] = e
    require(len(by_id) == 720 and len({k[0] for k in keys}) == 72, "unique assignments")
    require(Counter(e["split"] for e in episodes) == {"held-out":480, "pilot-exposed":240}, "splits")
    scored = [e for e in episodes if e["objective"] is not None]
    require(len(scored) == 665 and len(episodes)-len(scored) == 55, "endpoints")
    require([i for i,e in enumerate(episodes,1) if "unsealed" in e["termination"]] == [304,305,367,369], "unsealed")
    metric = obj(q / "METRICS.json")
    require(len(metric["metrics"]) == 11, "metric families")
    for field in "steps productive redundant exploratory interventions recoveries obstacles".split():
        require(sum(e["prefix"][field] for e in scored) == metric["summary"][field],field)
    receipts = manifest["receipts"]
    require(len(receipts) == sum(len(e["frames"]) for e in episodes) == 3653, "requests")
    require(sum(x["completion"]=="length" for x in receipts)==96,"length stops")
    for r in rows(q / "MATCHED.csv"):
        if r["subset"] != "unconditional":
            continue
        name = r["comparison"]
        if "M5 minus M4" in name:
            l = name[-2:]
            a,b = ("M4",l),("M5",l)
        else:
            a,b = (name[:2],name[-2:]),(name[:2],name.split(" minus ")[0][-2:])
        pairs = [(u,by_id["P1-"+u["task"]+"-"+b[0]+"-"+b[1]]) for u in episodes
                 if (u["config_id"],u["level"]) == a and r["split"] in ("all",u["split"])]
        counts = Counter("missing" if None in (u["objective"],v["objective"]) else
                         {(True,True):"both_met",(False,False):"both_missed",(False,True):"gain",(True,False):"loss"}[u["objective"],v["objective"]] for u,v in pairs)
        require(len(pairs)==int(r["planned"]) and all(counts[k]==int(r[k]) for k in "gain loss both_met both_missed missing".split()),name)
    for file in [root/"README.md",root/"PAPER_GUIDE.md",root/"TEAM_HANDOVER.md",root/"CHATGPT_START_HERE.md",root/"handover/README.md",*map(lambda f:root/f, [k for k in published if k.endswith("/README.md") and k.count("/")==1 and "prior-report" not in k and k!="handover/README.md"])]:
        for url in re.findall(r"\]\(([^)]+)\)",file.read_text(encoding="utf8")):
            if not url.startswith(("http:","https:","#")):
                require((file.parent/url.split("#")[0]).exists(),url)
    print("Qwen trial 1: 720 attempted, 665 scored, 55 interrupted. 3653 requests. Published files verified:",len(published))
    if "--browser" in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width in (390,1366):
                page=browser.new_page(viewport=dict(width=width,height=820),offline=True)
                errors=[]
                page.on("pageerror",lambda e:errors.append(type(e).__name__))
                page.goto((q/"REPORT.html").as_uri())
                page.locator("#schedule button").first.click(timeout=6000)
                require("#A1" in page.locator("#a").inner_text(), "first frame")
                page.locator("#next").click(timeout=6000)
                require("#B1" in page.locator("#a").inner_text() and not errors and page.evaluate("document.documentElement.scrollWidth<=innerWidth"),"offline replay")
                page.close()
            browser.close()
        print("Chromium offline replay verified at 390 and 1366 px.")

if __name__ == "__main__":
    main()
