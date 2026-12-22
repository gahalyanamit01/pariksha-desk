"""Hourly collector. Standard library only.
Reads the exam list in site/data/catalogue.json, checks news feeds and official
notice pages, and rewrites site/data/updates.json. A source that fails is
recorded as failed; earlier items are kept, never replaced with guesses."""
import collections, concurrent.futures as cf, datetime as dt, email.utils, hashlib, html, json, os, pathlib, re, sys, time
import urllib.parse, urllib.request, xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "site/data"
KEEP_DAYS, PER_EXAM, MAX_BYTES = 45, 40, 4_000_000
UA = "Mozilla/5.0 (compatible; ExamNoticeReader/1.0)"
OFFICIAL = [  # (name, page, default exam or None)
    ("UPSC", "https://www.upsc.gov.in/whats-new", None),
    ("SSC", "https://ssc.gov.in/", None),
    ("IBPS", "https://www.ibps.in/", None),
    ("NTA", "https://nta.ac.in/NoticeBoardArchive", None),
    ("RRB Chandigarh", "https://www.rrbcdg.gov.in/", None),
    ("UPPSC", "https://uppsc.up.nic.in/", "uppsc-pcs"),
    ("BPSC", "https://bpsc.bihar.gov.in/", "bpsc-cce"),
    ("RPSC", "https://rpsc.rajasthan.gov.in/news", "rpsc-ras"),
    ("MPPSC", "https://mppsc.mp.gov.in/", "mppsc-sse"),
    ("TNPSC", "https://tnpsc.gov.in/", "tnpsc-group-1"),
]
KINDS = [  # the first five are outcomes and beat the rest; see kind_of
    ("cut-off", r"cut.?offs?\b|qualifying marks|कट.?ऑफ"),
    ("score-card", r"score.?cards?\b|mark.?sheets?\b|marks (out|released)|स्कोर.?कार्ड"),
    ("answer-key", r"answer.?keys?\b|response sheet|objection|उत्तर कुंजी|आंसर"),
    ("admit-card", r"admit.?cards?\b|hall.?tickets?\b|call.?letters?\b|city (intimation )?slip|प्रवेश पत्र|एडमिट"),
    ("result", r"\bresults?\b|merit list|selection list|final list|shortlisted|परिणाम|रिजल्ट"),
    ("syllabus", r"syllabus|exam pattern|पाठ्यक्रम"),
    ("exam-date", r"exam(ination)? (date|schedule|calendar|city)|time.?table|datesheet|postpone|reschedul|calendar|annual planner|exam on\b|interview|परीक्षा तिथि"),
    ("notification", r"notification|advertisement|recruitment|vacanc|apply|registration|application|corrigendum|last date|\bposts\b|भर्ती|अधिसूचना|आवेदन"),
]
UNCONFIRMED = re.compile(r"\b(expected|likely|soon|awaited|tentative|when will|shortly|anytime|to be (released|declared|out|announced)|past trends|predict|memory.?based)\b", re.I)

NOISE = re.compile(r"answer practice|current affairs|\bboard (exams?|12th|10th)\b|\bclass (10|12)(th)?\b.*\b(time.?table|date.?sheet|board)", re.I)

def now(): return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
def iso(d): return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def parse(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
def kind_of(t):
    """Whichever outcome the headline names first; otherwise syllabus, date or notification."""
    hits = [(m.start(), k) for k, p in KINDS[:5] if (m := re.search(p, t, re.I))]
    return min(hits)[1] if hits else next((k for k, p in KINDS[5:] if re.search(p, t, re.I)), None)

def stale(t):
    """Old stories get republished with a new date; the years in the headline give them away."""
    years = [int(y) for y in re.findall(r"\b20[12]\d\b", t)]
    return bool(years) and max(years) < now().year - 1

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-IN,en"})
    with urllib.request.urlopen(req, timeout=20) as r: return r.read(MAX_BYTES)

def exam_of(title, exams, hint=None):
    """The hinted exam wins if the title fits it, else the first exam that fits."""
    hits = [e["id"] for e in exams if re.search(e["match"], title, re.I)]
    return hint if hint in hits else hits[0] if hits else None

def item(title, url, source, exam, date, seen, official=False):
    k = kind_of(title)
    if not k or not exam or stale(title) or NOISE.search(title) or not re.match(r"https?://", url): return None
    key = re.sub(r"[^a-z0-9\u0900-\u097f]+", "", title.lower())
    return dict(id=hashlib.sha1((exam + (url if official else key)).encode()).hexdigest()[:12], title=title[:240], url=url, source=source,
                exam=exam, kind=k, date=date, seen=seen, official=official, unconfirmed=bool(not official and UNCONFIRMED.search(title)))

def from_rss(raw, exams, hint, seen, limit_days=KEEP_DAYS):
    out, t = [], parse(seen)
    if b"<!ENTITY" in raw: raise ValueError("entity declarations refused")
    for n in ET.fromstring(raw).iter("item"):
        title, link = clean(n.findtext("title")), (n.findtext("link") or "").strip()
        src = clean(next((c.text for c in n if c.tag.split("}")[-1].lower() == "source"), "")) 
        if src and title.endswith(" - " + src): title = title[:-len(src) - 3]
        if "bing.com" in link:
            link = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get("url", [link])[0]
        try: d = email.utils.parsedate_to_datetime(n.findtext("pubDate"))
        except (TypeError, ValueError): continue
        if d.tzinfo is None: d = d.replace(tzinfo=dt.timezone.utc)
        if d > t + dt.timedelta(hours=1) or d < t - dt.timedelta(days=limit_days): continue
        i = item(title, link, src or urllib.parse.urlparse(link).hostname or "News", exam_of(title, exams, hint), iso(d), seen)
        if i: out.append(i)
    return out

class Links(HTMLParser):
    def __init__(s): super().__init__(); s.out, s.href, s.buf = [], None, []
    def handle_starttag(s, tag, a):
        if tag == "a": s.href, s.buf = dict(a).get("href"), []
    def handle_data(s, d):
        if s.href: s.buf.append(d)
    def handle_endtag(s, tag):
        if tag == "a" and s.href: s.out.append((clean(" ".join(s.buf)), s.href)); s.href = None

def from_page(raw, base, name, default, exams, seen):
    p = Links(); p.feed(raw.decode("utf-8", "replace")); out = []
    for text, href in p.out:
        if len(text) < 18 or not re.search(r"\b20\d\d\b", text) or href.startswith(("#", "javascript", "mailto")): continue
        # Official notices rarely repeat the commission's name, so test with it added.
        exam = exam_of(f"{name} {text}", exams, default) or default
        i = item(text, urllib.parse.urljoin(base, href), name, exam, None, seen, True)
        if i: out.append(i)
    return out[:80]

def collect(cat, old, get=fetch, official=OFFICIAL):
    seen, exams = iso(now()), cat["exams"]
    known = {i["id"]: i for i in old.get("items", [])}
    baseline = set(old.get("official_seen", []))          # official pages read at least once
    google = lambda q: "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q + " when:30d", "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
    bing = lambda q: "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", "mkt": "en-IN"})

    def news(e):
        """Google twice, then Bing. An empty answer moves on to the next try, since
        a throttled feed can look empty. True means at least one feed answered."""
        answered = False
        for n, make in enumerate((google, google, bing)):
            if n == 1 and get is fetch: time.sleep(3)
            try: found = from_rss(get(make(e["q"])), exams, e["id"], seen); answered = True
            except Exception: continue
            if found: return True, found, None
        return answered, [], None
    def page(o):
        try: return o, from_page(get(o[1]), o[1], o[0], o[2], exams, seen), None
        except Exception as x: return o, [], type(x).__name__

    with cf.ThreadPoolExecutor(4) as pool:
        nres, pres = list(pool.map(news, exams)), list(pool.map(page, official))
    fresh = [i for _, items, _ in nres for i in items]
    sources = []
    for (name, url, _), items, err in pres:
        # An empty page usually means a script-only site, so report it rather than call it a success.
        sources.append(dict(name=name, url=url, ok=not err and bool(items), items=len(items), error=err or (None if items else "no readable notices")))
        for i in items:
            if name in baseline: i["date"] = seen          # appeared since the last check
            fresh.append(i)
        if items: baseline.add(name)
    good = sum(1 for r in nres if r[0])
    sources.insert(0, dict(name="News feeds", url="https://news.google.com", ok=good >= len(exams) / 2, items=sum(len(r[1]) for r in nres),
                           error=None if good == len(exams) else f"{len(exams) - good} of {len(exams)} searches failed"))
    added = 0
    for i in fresh:
        if i["id"] not in known: known[i["id"]] = i; added += 1
    floor = iso(now() - dt.timedelta(days=KEEP_DAYS))
    items = sorted((i for i in known.values() if (i["date"] or i["seen"]) >= floor), key=lambda i: (i["date"] or "", i["seen"]), reverse=True)
    count = collections.Counter(); kept = []
    for i in items:                                       # a cap per exam, so busy exams never push out quiet ones
        count[i["exam"]] += 1
        if count[i["exam"]] <= PER_EXAM or i["official"]: kept.append(i)
    items = kept
    worked = any(s["ok"] for s in sources)
    return dict(checked=seen, hourly=bool(os.environ.get("GITHUB_ACTIONS")), last_success=seen if worked else old.get("last_success"), added=added, sources=sources,
                official_seen=sorted(baseline), items=items), worked

def main():
    cat = json.loads((DATA / "catalogue.json").read_text()); f = DATA / "updates.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    new, worked = collect(cat, old)
    tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(new, ensure_ascii=False, indent=0)); tmp.replace(f)
    print(f"{new['added']} new, {len(new['items'])} kept")
    for s in new["sources"]: print(" ", "ok  " if s["ok"] else "FAIL", s["name"], s["items"], s["error"] or "")
    return 0 if worked else 1

if __name__ == "__main__": sys.exit(main())
