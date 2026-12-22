import threading
from replay import HTTPServer,Viewer
from playwright.sync_api import sync_playwright
from pathlib import Path
with HTTPServer(("127.0.0.1",8631),Viewer) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    b=pw.chromium.launch(headless=True)
    try:
        for url in ("http://127.0.0.1:8631/",Path(__file__).with_name("LIVE_DIAGNOSTIC_REPORT.html").resolve().as_uri()):
            p=b.new_page()
            p.set_default_timeout(3000)
            p.goto(url)
            p.context.set_offline(True)
            if "run_started" not in p.inner_text("pre"):raise ValueError()
            p.locator("#cursor").press("End")
            if "run_completed" not in p.inner_text("pre"):raise ValueError()
            p.close()
        print("Replay passed")
    finally:
        b.close()
        server.shutdown()

