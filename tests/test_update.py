import json, pathlib, sys, unittest, email.utils, datetime as dt
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "scripts"))
import update as u
CAT = json.loads((R / "site/data/catalogue.json").read_text()); EX = CAT["exams"]
def rss(*rows):
    d = email.utils.format_datetime(u.now())
    return ("<rss><channel>" + "".join(f"<item><title>{t} - Paper</title><link>{l}</link><pubDate>{d}</pubDate><source url='x'>Paper</source></item>" for t, l in rows) + "</channel></rss>").encode()
class T(unittest.TestCase):
    def test_exam_and_kind(self):
        for title, exam, kind in [
            ("SSC CGL Tier 1 result 2026 declared", "ssc-cgl", "result"),
            ("RPSC RAS Prelims Result 2026 Out, Merit List and Cut Off Marks", "rpsc-ras", "result"),
            ("UP Police constable recruitment admit card out", "up-police", "admit-card"),
            ("Examination Notification: Combined Defence Services Examination (I), 2027", "upsc-cds", "notification"),
            ("Final Result: Indian Economic Service Examination, 2026", None, "result"),
            ("NEET PG 2026 cut-off reduced", "neet-pg", "cut-off"),
            ("NEET UG 2027 registration begins", "neet-ug", "notification"),
            ("CUET PG 2027 admit card out", "cuet-pg", "admit-card"),
            ("TNPSC Group 4 hall ticket released", "tnpsc-group-4", "admit-card"),
            ("TNPSC Group 1 answer key out", "tnpsc-group-1", "answer-key"),
            ("UPSC civil services mains result out", "upsc-cse", "result"),
            ("IBPS Clerk scorecard 2026 released", "ibps-clerk", "score-card")]:
            self.assertEqual((u.exam_of(title, EX), u.kind_of(title)), (exam, kind), title)
    def test_unrelated_dropped(self):
        self.assertIsNone(u.exam_of("NDA wins Bihar seats, BJP result", EX))
        self.assertIsNone(u.exam_of("NTPC share price hits high", EX))
    def test_noise(self):
        self.assertIsNone(u.exam_of("OSSC CGL Final Result 2026 Out", EX))
        for t in ("SSC CGL Tier-I Exam 2017 final answer keys", "CGBSE Class 12 board exam timetable avoids JEE Main"):
            self.assertIsNone(u.item(t, "https://a.in", "x", "ssc-cgl", None, u.iso(u.now())), t)
    def test_bad_links_dropped(self):
        self.assertEqual(u.from_rss(rss(("SSC CGL result out", "javascript:alert(1)")), EX, "ssc-cgl", u.iso(u.now())), [])
    def test_failure_keeps_old(self):
        def down(url): raise OSError("down")
        first, ok = u.collect(CAT, {}, lambda x: rss(("SSC CGL result out", "https://a.in/1")) if "google" in x else down(x))
        self.assertTrue(ok); self.assertEqual(len(first["items"]), 1)
        second, ok = u.collect(CAT, first, down)
        self.assertFalse(ok); self.assertEqual(len(second["items"]), 1); self.assertEqual(second["last_success"], first["last_success"])
    def test_empty_google_falls_back(self):
        get = lambda x: rss() if "google" in x else rss(("SSC CGL result out", "https://b.in/1")) if "bing" in x else b""
        d, _ = u.collect(CAT, {}, get); self.assertEqual(len(d["items"]), 1)
    def test_official_new_vs_baseline(self):
        page = lambda extra="": f"<a href='/a.pdf'>Mains Result: Civil Services Examination 2026</a>{extra}".encode()
        off = [("UPSC", "https://upsc.gov.in/whats-new", None)]
        g = lambda e: (lambda x: page(e) if "upsc.gov" in x else rss())
        a, _ = u.collect(CAT, {}, g(""), off); self.assertIsNone(a["items"][0]["date"])
        b, _ = u.collect(CAT, a, g("<a href='/b.pdf'>Notification: Civil Services Examination 2027</a>"), off)
        self.assertEqual([bool(i["date"]) for i in b["items"]], [True, False])
        self.assertEqual(b["items"][0]["url"], "https://upsc.gov.in/b.pdf")
unittest.main()
