"""Temporary one-off search (thread check, Dec 2026): looks for recent papers and
preprints by Prof. Hall's group in several public sources and lists any that are
not yet on the Publications page. Prints only; changes nothing. Removed after use."""
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher

import yaml

UA = "utacousticmems-publication-search/1.0 (+https://github.com/utacousticmems/utacousticmems.github.io)"
SINCE = "2025-06-01"
ORCID = "0000-0001-5237-8927"
OA_IDS = ["A5085364400", "A5112463774"]
ARXIV_RE = re.compile(r"(?:arxiv\.org/abs/|10\.48550/arxiv\.|arxiv:\s*)(\d{4}\.\d{4,5})", re.I)


def fold(s):
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()


def ntitle(t):
    t = re.sub(r"<[^<>]*>", "", str(t or ""))
    return re.sub(r"[^a-z0-9]+", "", fold(t))


def ndoi(d):
    d = str(d or "").strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)


def arxiv_id(*vals):
    for v in vals:
        m = ARXIV_RE.search(str(v or ""))
        if m:
            return m.group(1)
    return ""


def get(url, accept="application/json", tries=5):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    delay = 3
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            print(f"   ! HTTP {e.code} for {url[:160]}")
            return None
        except Exception as e:  # noqa: BLE001
            if i < tries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            print(f"   ! {type(e).__name__} {e} for {url[:160]}")
            return None


def getj(url, **kw):
    t = get(url, **kw)
    if not t:
        return None
    try:
        return json.loads(t)
    except Exception:  # noqa: BLE001
        print("   ! not JSON:", t[:200])
        return None


# ---------------------------------------------------------------- the page
entries = yaml.safe_load(open("_data/publications.yml", encoding="utf-8"))
page_dois, page_arx, page_titles = set(), set(), []
group_names = set()
for e in entries:
    if not isinstance(e, dict):
        continue
    if e.get("doi"):
        page_dois.add(ndoi(e["doi"]))
    a = arxiv_id(e.get("url"), e.get("doi"))
    if a:
        page_arx.add(a)
    page_titles.append((ntitle(e.get("title")), e))
    if e.get("era") != "pre-ut" and int(e.get("year") or 0) >= 2019:
        for n in str(e.get("authors") or "").split(","):
            n = n.strip()
            if n and "et al" not in n and n.split()[-1] != "Hall":
                group_names.add(fold(n.split()[-1]))
print(f"Page: {len(entries)} entries, {len(page_dois)} DOIs, {len(page_arx)} arXiv numbers")
print("Co-author family names used to confirm a match:", ", ".join(sorted(group_names)))


def on_page(doi, arx, title):
    d = ndoi(doi)
    if d and d in page_dois:
        return "same DOI"
    a = arxiv_id(arx, doi)
    if a and a in page_arx:
        return "same arXiv"
    nt = ntitle(title)
    best = (0.0, None)
    for t, e in page_titles:
        if not t or not nt:
            continue
        r = 1.0 if t == nt else SequenceMatcher(None, t, nt).ratio()
        if r > best[0]:
            best = (r, e)
    if best[0] >= 0.9:
        e = best[1]
        return f"title matches page entry ({e.get('type')}, {e.get('year')}, {e.get('venue')})"
    return ""


def is_hall(name):
    f = fold(name).replace(".", " ").replace(",", " , ")
    toks = f.split()
    if "hall" not in toks:
        return False
    if "," in toks:  # "Hall , Neal A"
        fam = toks[: toks.index(",")]
        giv = toks[toks.index(",") + 1:]
    else:
        fam, giv = toks[-1:], toks[:-1]
    return fam == ["hall"] and bool(giv) and giv[0].startswith("n")


def group_hits(names):
    fams = set()
    for n in names:
        f = fold(n)
        f = f.split(",")[0] if "," in f else (f.split()[-1] if f.split() else "")
        fams.add(re.sub(r"[^a-z\-]", "", f))
    return sorted(fams & group_names)


found = {}  # key -> record


def add(src, title, authors, date, doi="", url="", venue="", kind="", orcid_ok=False):
    authors = [a for a in authors if a]
    if not title:
        return
    hall = any(is_hall(a) for a in authors) or orcid_ok
    hits = group_hits(authors)
    if not hall:
        return
    if not orcid_ok and not hits:
        return  # another Neal Hall, most likely
    a = arxiv_id(url, doi)
    key = f"arxiv:{a}" if a else (ndoi(doi) or ntitle(title))
    rec = found.setdefault(key, {
        "title": re.sub(r"\s+", " ", re.sub(r"<[^<>]*>", "", title)).strip(),
        "authors": authors, "date": date or "", "doi": doi or "", "url": url or "",
        "venue": venue or "", "kind": kind or "", "sources": set(), "hits": hits,
    })
    rec["sources"].add(src)
    if date and (not rec["date"] or date < rec["date"]):
        rec["date"] = date
    for k, v in (("doi", doi), ("url", url), ("venue", venue), ("kind", kind)):
        if v and not rec[k]:
            rec[k] = v


# ---------------------------------------------------------------- arXiv
print("\n== arXiv")
ARXIV_QUERIES = [
    'au:"Neal A. Hall"', 'au:"Neal Hall"', 'au:"N. A. Hall"', "au:Hall_N_A",
    "au:Hall_N AND au:Liu_Z", "au:Hall_N AND au:Lu_R", "au:Hall_N AND au:Meng_Y",
    "au:Hall_N AND au:Niu_X", "au:Hall_N AND au:Wang_Y", "au:Hall_N AND au:Hsu_T",
    "au:Vatankhah", "au:Leskowitz", "au:Chulukhadze", 'au:"Zihuan Liu"',
    'au:"Ruochen Lu"', 'au:"Yuqi Meng"', 'au:"Xiaoyu Niu"', 'au:"Tzu-Hsuan Hsu"',
    "au:Hall AND au:Lu", "au:Hall AND au:Liu", "au:Hall AND au:Meng", "au:Hall AND au:Niu",
    "au:Hall AND au:Wang", "au:Hall AND au:Hsu", "au:Hall AND au:Hu",
]
ns = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
for q in ARXIV_QUERIES:
    url = ("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({
        "search_query": q, "sortBy": "submittedDate", "sortOrder": "descending",
        "start": 0, "max_results": 100}))
    xml = get(url, accept="application/atom+xml")
    time.sleep(3.5)
    if not xml:
        continue
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as e:
        print("   ! parse error", e)
        continue
    n = kept = 0
    for ent in root.findall("a:entry", ns):
        n += 1
        pub = (ent.findtext("a:published", "", ns) or "")[:10]
        if pub < SINCE:
            continue
        title = ent.findtext("a:title", "", ns)
        authors = [x.findtext("a:name", "", ns) for x in ent.findall("a:author", ns)]
        link = ent.findtext("a:id", "", ns)
        jref = ent.findtext("arxiv:journal_ref", "", ns)
        jdoi = ent.findtext("arxiv:doi", "", ns)
        before = len(found)
        add("arXiv", title, authors, pub, doi="", url=link, venue="arXiv" + (f" (journal ref: {jref})" if jref else ""),
            kind="preprint")
        a = arxiv_id(link)
        if f"arxiv:{a}" in found and jdoi:
            found[f"arxiv:{a}"]["journal_doi"] = jdoi
        kept += len(found) > before
    print(f"  {q}: {n} results, {kept} new group items")

# ---------------------------------------------------------------- OpenAlex
print("\n== OpenAlex")


def oa_add(w, how):
    loc = w.get("primary_location") or {}
    src = (loc.get("source") or {}).get("display_name") or ""
    authors = [(x.get("author") or {}).get("display_name") or x.get("raw_author_name") or "" for x in w.get("authorships") or []]
    orcid_ok = any(ORCID in str((x.get("author") or {}).get("orcid") or "") for x in w.get("authorships") or [])
    add("OpenAlex", w.get("display_name"), authors, w.get("publication_date"), doi=ndoi(w.get("doi")),
        url=loc.get("landing_page_url") or "", venue=src, kind=w.get("type") or "", orcid_ok=orcid_ok)


OA_FIELDS = "id,doi,display_name,publication_date,type,primary_location,authorships"
oa_filters = [f"author.orcid:{ORCID}", "author.id:" + "|".join(OA_IDS)]
for nm in ["Neal A. Hall", "Neal Hall", "N. A. Hall", "Vatankhah", "Leskowitz", "Chulukhadze", "Zihuan Liu"]:
    oa_filters.append("raw_author_name.search:" + nm)
for f in oa_filters:
    total = 0
    for page in range(1, 4):
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": f"{f},from_publication_date:{SINCE}", "per-page": 200, "page": page,
            "sort": "publication_date:desc", "select": OA_FIELDS}, safe=":,|")
        d = getj(url)
        res = (d or {}).get("results") or []
        for w in res:
            oa_add(w, f)
        total += len(res)
        if len(res) < 200:
            break
        time.sleep(0.5)
    print(f"  {f}: {total} works")
    time.sleep(0.5)

# ---------------------------------------------------------------- Crossref
print("\n== Crossref")


def cr_add(it):
    authors = []
    orcid_ok = False
    for a in it.get("author") or []:
        authors.append(f"{a.get('given', '')} {a.get('family', '')}".strip() or a.get("name", ""))
        if ORCID in str(a.get("ORCID") or ""):
            orcid_ok = True
    date = ""
    for k in ("published-online", "published-print", "posted", "issued", "created"):
        parts = ((it.get(k) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            date = "-".join(f"{p:02d}" if i else str(p) for i, p in enumerate(parts))
            break
    title = (it.get("title") or [""])[0]
    venue = (it.get("container-title") or [""])[0]
    if not venue and it.get("institution"):
        venue = (it["institution"][0] or {}).get("name", "")
    if it.get("type") == "posted-content":
        venue = venue or (it.get("group-title") or "") or "preprint server"
    add("Crossref", title, authors, date, doi=ndoi(it.get("DOI")), venue=venue or it.get("publisher", ""),
        kind=it.get("type", ""), orcid_ok=orcid_ok)


cr_queries = [{"filter": f"orcid:{ORCID},from-created-date:{SINCE}"}]
for nm in ["Neal A. Hall", "Neal Hall", "Vatankhah", "Leskowitz", "Chulukhadze", "Zihuan Liu", "Yuqi Meng", "Xiaoyu Niu"]:
    cr_queries.append({"query.author": nm, "filter": f"from-created-date:{SINCE}"})
def cr_created(it):
    return ((it.get("created") or {}).get("date-time") or "")[:10]


for q in cr_queries:
    params = dict(q, rows=300, sort="created", order="desc")
    d = getj("https://api.crossref.org/works?" + urllib.parse.urlencode(params, safe=":,"))
    msg = (d or {}).get("message") or {}
    items = msg.get("items") or []
    for it in items:
        cr_add(it)
    oldest = min((cr_created(i) for i in items if cr_created(i)), default="")
    print(f"  {q}: {len(items)} of {msg.get('total-results')} items (newest-first window reaches back to {oldest})")
    time.sleep(1)

print("  -- relevance-ranked pairs (Hall + a group member), created since 2026-06-01:")
for nm in ["Neal Hall Zihuan Liu", "Neal Hall Yuqi Meng", "Neal Hall Xiaoyu Niu", "Neal Hall Ruochen Lu",
           "Neal Hall Ehsan Vatankhah", "Neal Hall William Leskowitz", "Neal Hall Tzu-Hsuan Hsu",
           "Neal Hall Wenhan Wang", "Neal Hall Qi Hu", "Neal Hall Yen-Cheng Wang"]:
    params = {"query.author": nm, "filter": "from-created-date:2026-06-01", "rows": 40}
    d = getj("https://api.crossref.org/works?" + urllib.parse.urlencode(params, safe=":,"))
    items = ((d or {}).get("message") or {}).get("items") or []
    before = len(found)
    for it in items:
        cr_add(it)
    print(f"  {nm}: top {len(items)} checked, {len(found) - before} new group items")
    time.sleep(1)

print("  -- all preprint-server records (posted-content) with a Hall author, created since 2026-06-01:")
cursor, n = "*", 0
for _ in range(20):
    params = {"query.author": "Hall", "filter": "type:posted-content,from-created-date:2026-06-01",
              "rows": 1000, "cursor": cursor}
    d = getj("https://api.crossref.org/works?" + urllib.parse.urlencode(params, safe=":,*"))
    msg = (d or {}).get("message") or {}
    items = msg.get("items") or []
    for it in items:
        cr_add(it)
    n += len(items)
    cursor = msg.get("next-cursor")
    if not items or not cursor:
        break
    time.sleep(1)
print(f"  posted-content sweep: {n} records checked (total {msg.get('total-results')})")

# ---------------------------------------------------------------- DataCite (arXiv DOIs, Zenodo, ...)
print("\n== DataCite")
for q in ['creators.name:"Hall, Neal"', 'creators.name:"Hall, Neal A."', "creators.name:Vatankhah",
          "creators.name:Leskowitz", "creators.name:Chulukhadze"]:
    url = "https://api.datacite.org/dois?" + urllib.parse.urlencode({
        "query": q + f" AND created:[{SINCE} TO *]", "page[size]": 100, "sort": "-created"})
    d = getj(url, accept="application/vnd.api+json")
    data = (d or {}).get("data") or []
    for it in data:
        at = it.get("attributes") or {}
        title = ((at.get("titles") or [{}])[0]).get("title", "")
        authors = [c.get("name", "") for c in at.get("creators") or []]
        date = (at.get("created") or "")[:10]
        add("DataCite", title, authors, date, doi=ndoi(at.get("doi")), url=at.get("url") or "",
            venue=at.get("publisher") if isinstance(at.get("publisher"), str) else (at.get("publisher") or {}).get("name", ""),
            kind=((at.get("types") or {}).get("resourceTypeGeneral") or ""))
    print(f"  {q}: {len(data)} records")
    time.sleep(1)

# ---------------------------------------------------------------- ORCID
print("\n== ORCID")
d = getj(f"https://pub.orcid.org/v3.0/{ORCID}/works")
groups = (d or {}).get("group") or []
print(f"  {len(groups)} work groups on the ORCID record")
for g in groups:
    s = (g.get("work-summary") or [{}])[0]
    pd = s.get("publication-date") or {}
    y = ((pd.get("year") or {}).get("value")) or ""
    m = ((pd.get("month") or {}).get("value")) or "01"
    dd = ((pd.get("day") or {}).get("value")) or "01"
    date = f"{y}-{m}-{dd}" if y else ""
    if date and date < SINCE:
        continue
    title = ((s.get("title") or {}).get("title") or {}).get("value", "")
    doi = url = ""
    for x in ((g.get("external-ids") or {}).get("external-id") or []):
        if x.get("external-id-type") == "doi":
            doi = x.get("external-id-value", "")
        if x.get("external-id-type") == "arxiv":
            url = "https://arxiv.org/abs/" + x.get("external-id-value", "").replace("arXiv:", "")
    venue = ((s.get("journal-title") or {}) or {}).get("value", "")
    add("ORCID", title, ["Neal A. Hall"], date, doi=doi, url=url, venue=venue, kind=s.get("type", ""), orcid_ok=True)

# ---------------------------------------------------------------- Semantic Scholar
print("\n== Semantic Scholar")
d = getj("https://api.semanticscholar.org/graph/v1/author/search?" + urllib.parse.urlencode(
    {"query": "Neal A. Hall", "fields": "name,paperCount,affiliations", "limit": 20}))
cands = [a for a in (d or {}).get("data") or [] if is_hall(a.get("name", ""))]
d2 = getj("https://api.semanticscholar.org/graph/v1/author/search?" + urllib.parse.urlencode(
    {"query": "Neal Hall", "fields": "name,paperCount,affiliations", "limit": 20}))
seen_ids = {a["authorId"] for a in cands}
cands += [a for a in (d2 or {}).get("data") or [] if is_hall(a.get("name", "")) and a["authorId"] not in seen_ids]
print("  author profiles:", ", ".join(f"{a['name']} ({a['authorId']}, {a.get('paperCount')} papers)" for a in cands))
for a in cands[:8]:
    time.sleep(3)
    p = getj(f"https://api.semanticscholar.org/graph/v1/author/{a['authorId']}/papers?" + urllib.parse.urlencode(
        {"fields": "title,publicationDate,year,externalIds,venue,authors,publicationTypes", "limit": 500}))
    papers = (p or {}).get("data") or []
    n = 0
    for x in papers:
        date = x.get("publicationDate") or (f"{x.get('year')}-01-01" if x.get("year") else "")
        if not date or date < SINCE:
            continue
        ext = x.get("externalIds") or {}
        n += 1
        add("Semantic Scholar", x.get("title"), [y.get("name", "") for y in x.get("authors") or []], date,
            doi=ndoi(ext.get("DOI")), url=("https://arxiv.org/abs/" + ext["ArXiv"]) if ext.get("ArXiv") else "",
            venue=x.get("venue") or "", kind=",".join(x.get("publicationTypes") or []))
    print(f"  {a['name']} ({a['authorId']}): {len(papers)} papers, {n} since {SINCE}")

# ---------------------------------------------------------------- Google Patents
print("\n== Google Patents (newest first)")
for q in ['inventor="Neal A. Hall"', 'inventor="Neal Hall"', 'inventor="Hall Neal"']:
    inner = urllib.parse.urlencode({"inventor": q.split("=", 1)[1].strip('"'), "sort": "new", "num": "50"})
    d = getj("https://patents.google.com/xhr/query?" + urllib.parse.urlencode({"url": inner, "exp": ""}))
    res = (((d or {}).get("results") or {}).get("cluster") or [{}])[0].get("result") or []
    print(f"  {q}: {len(res)} results")
    for r in res[:25]:
        pat = r.get("patent") or {}
        pn = pat.get("publication_number", "")
        title = re.sub(r"<[^<>]*>", "", pat.get("title", "")).strip()
        inv = re.sub(r"<[^<>]*>", "", pat.get("inventor", ""))
        pubd = pat.get("publication_date", "")
        prio = pat.get("priority_date", "")
        assg = re.sub(r"<[^<>]*>", "", pat.get("assignee", ""))
        if pubd and pubd < SINCE:
            continue
        print(f"    {pubd}  {pn}  {title}  | inventors: {inv} | assignee: {assg} | priority {prio}")
    time.sleep(2)

# ---------------------------------------------------------------- report
print("\n================ RESULTS ================")
new, known = [], []
for k, r in sorted(found.items(), key=lambda kv: kv[1]["date"], reverse=True):
    why = on_page(r["doi"], r["url"], r["title"])
    jd = r.get("journal_doi")
    if not why and jd:
        why = on_page(jd, "", "")
        why = (why + " (journal version)") if why else ""
    (known if why else new).append((k, r, why))

print(f"\nNOT ON THE PAGE ({len(new)}):")
for k, r, _ in new:
    print(f"\n* {r['date']}  {r['title']}")
    print(f"  authors: {', '.join(r['authors'])}")
    print(f"  venue: {r['venue']} | type: {r['kind']} | doi: {r['doi']} | url: {r['url']}")
    if r.get("journal_doi"):
        print(f"  journal DOI noted on arXiv: {r['journal_doi']}")
    print(f"  found in: {', '.join(sorted(r['sources']))} | group co-authors: {', '.join(r['hits'])}")

print(f"\nALREADY ON THE PAGE ({len(known)}):")
for k, r, why in known:
    print(f"  {r['date']}  {r['title'][:90]}  [{why}] <- {', '.join(sorted(r['sources']))}")
