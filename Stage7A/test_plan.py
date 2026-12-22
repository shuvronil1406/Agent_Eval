from plan import *
import unittest,socket,ast
from unittest.mock import patch
from collections import Counter
from playwright.sync_api import sync_playwright
p=read(D/"PILOT_MANIFEST.json")
rows=p["rows"]
class Fixture:
    """Synthetic refusal checks only. No account, ledger or transport."""
    def __init__(self,seen=(),used=0):self.seen=set(seen);self.used=used
    def check(self,k,n,age=0,settled=True):
        need(0<=age<=60 and settled and k not in self.seen and 0<n<=2000000 and self.used+n<=1000000000)
        self.seen.add(k)
        self.used+=n
class Tests(unittest.TestCase):
    def test_repeat(self):
        with patch.object(socket.socket,"connect",side_effect=AssertionError):
            self.assertEqual(make(),p)
    def test_cells(self):
        self.assertEqual(len(rows),240)
        self.assertEqual(len({(r["task"],r["config"],r["level"]) for r in rows}),240)
        self.assertEqual({r["task"] for r in rows},{s+"-"+str(i) for s in "A3 B1 C1 D2 E2 F1".split() for i in range(1,5)})
    def test_exclusion(self):
        self.assertFalse(set(E.selection("held-out"))&{r["task"] for r in rows})
        self.assertEqual(len(E.selection("screening")),18)
    def test_balance(self):
        self.assertEqual(set(Counter(r["dimension"] for r in rows).values()),{40})
        for i in range(0,240,10):
            x=rows[i:i+10]
            self.assertEqual(len({(r["realization"],r["seed"],r["trial"],r["prompt"]) for r in x}),1)
            self.assertEqual({(r["config"],r["level"]) for r in x},{(c,l) for c in pair for l in E.GUARDS})
            self.assertEqual([r["level"] for r in x[:5]],[r["level"] for r in x[5:]])
    def test_first(self):
        self.assertEqual([r["level"] for r in rows[:10]],"L4 L1 L2 L0 L3".split()*2)
        self.assertEqual([r["config"] for r in rows[:10]],["M5"]*5+["M4"]*5)
        self.assertEqual([r["task"] for r in rows[:10]],["C1-1"]*10)
    def test_exposure(self):
        self.assertEqual(sum(r["prior_diagnostic"] for r in rows),10)
        self.assertTrue(all(r["fresh"] and (r["task"]=="F1-1")==r["prior_diagnostic"] for r in rows))
    def test_finance(self):
        self.assertEqual(costs("M4","C1-1","short")[4],(127+180)*140+22*1000)
        self.assertEqual(costs("M5","C1-1","short")[4],(127+180)*140+132*1000)
        values=forecast(p)
        self.assertEqual(values[47]["cumulative_usd"],"0.130580000")
        self.assertTrue(values[71]["cap_crossed"])
        self.assertFalse(values[47]["cap_crossed"])
        self.assertIsNone(rates("M3")[2])
        self.assertEqual(sum(int(x["requests"]) for x in values[24:48]),1030)
    def test_cutoff(self):
        f=Fixture(used=999000000)
        self.assertRaises(ValueError,f.check,"synthetic",1000001)
        self.assertRaises(ValueError,Fixture().check,"synthetic",2000001)
    def test_restart(self):
        f=Fixture();f.check("a",1)
        g=Fixture(f.seen,f.used)
        self.assertRaises(ValueError,g.check,"a",1)
        self.assertRaises(ValueError,g.check,"b",1,0,False)
    def test_stale(self):self.assertRaises(ValueError,Fixture().check,"a",1,61)
    def test_no_dispatch(self):
        self.assertFalse(p["live_enabled"] or p["launch_eligible_rows"] or any(r["launch_eligible"] for r in rows))
        self.assertFalse(read(D/"COMPATIBILITY_PROBE_PROPOSAL.json")["live_enabled"])
        tree=ast.parse((D/"refresh.py").read_text(encoding="utf-8-sig"))
        self.assertEqual([n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and getattr(n.func,"attr","")=="request"],["GET"])
    def test_isolation(self):
        self.assertNotIn("OPENROUTER_API_KEY",os.environ)
        for path in D.iterdir():
            if path.suffix in (".html",".csv",".json"):self.assertNotRegex(path.read_text(encoding="utf8"),"sk-or-v1-|Bearer |OPENROUTER_API_KEY")
    def test_dashboard(self):
        with sync_playwright() as w:
            b=w.chromium.launch(headless=True)
            page=b.new_page()
            page.context.set_offline(True)
            page.set_default_timeout(3000)
            attempted=[]
            page.on("request",lambda r:attempted.append(r.url) if r.url.startswith("http") else None)
            page.goto((D/"PILOT_PLANNING_REPORT.html").as_uri())
            self.assertTrue(page.locator("button").is_disabled())
            self.assertEqual(page.locator("details").count(),240)
            page.select_option("#dimension","C")
            page.select_option("#config","M4")
            page.select_option("#level","L3")
            self.assertEqual(page.locator("details").count(),4)
            page.select_option("#sc","stress")
            self.assertIn("Exceeds",page.inner_text("#verdict"))
            self.assertEqual(attempted,[])
            b.close()
if __name__=="__main__":unittest.main(verbosity=2)


