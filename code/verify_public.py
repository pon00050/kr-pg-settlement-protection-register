#!/usr/bin/env python3
"""Re-check this register. Standard library only (Python 3.8+). Exit 1 on any failure.

    python3 code/verify_public.py           # offline: file fingerprints, and every count in data/counts.json
                                            # recomputed from data/register.csv
    python3 code/verify_public.py --fetch   # also re-read each firm's own notice page (1 request per second, no login)

With --fetch, each row is reported as:
  STILL_STATES  the page names the firm and still states every recorded custodian, method and share
  DIFFERENT     the page was read but something recorded is missing. The firm may have posted a newer notice
                elsewhere on its site; open the link and see.
  UNCHECKED     the page could not be read by script (error, or too little text). This is NOT evidence of change.
  MANUAL        the notice loads only in a browser (check_mode = browser); open the link and compare by eye.
Controls: a nonsense word must be absent from every page (otherwise the row is INVALID). This checks that the record is
still on the page. It does not check compliance with anything.
"""
import csv, hashlib, html, json, pathlib, re, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAIL = []
NONSENSE = "zzqxv청록무반응"
METHODS = ["특정금전신탁", "금전채권신탁", "지급보증보험", "보증보험", "신탁", "예치"]


def rows():
    with open(ROOT / "data" / "register.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def offline():
    sums = ROOT / "SHA256SUMS.txt"
    for line in sums.read_text(encoding="utf-8").splitlines():
        h, name = line.split("  ", 1)
        p = ROOT / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            FAIL.append(f"fingerprint mismatch: {name}")
    rs = rows()
    got = dict(n=len(rs), trust=0, gi=0, dep=0, multi=0, none=0, asof=0, updated=0)
    for r in rs:
        cls = [c for c in r["method_class"].split(";") if c]
        got["trust"] += "trust" in cls
        got["gi"] += "guarantee_insurance" in cls
        got["dep"] += "deposit" in cls
        got["multi"] += len(cls) > 1
        got["none"] += not cls
        got["asof"] += r["as_of_stated"][:2] == "20"
        got["updated"] += r["change_since_2026_11_04"] == "newer notice"
    want = json.loads((ROOT / "data" / "counts.json").read_text(encoding="utf-8"))
    for k, v in got.items():
        if want.get(k) != v:
            FAIL.append(f"count {k}: published {want.get(k)}, recomputed {v}")
    print(f"offline: {len(rs)} rows; counts recomputed {got}")


def text_of(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (verify_public.py; read-only)"})
    resp = urllib.request.urlopen(req, timeout=30)
    b = resp.read()
    cs = resp.headers.get_content_charset() or ""
    m = re.search(rb"charset=[\"']?([A-Za-z0-9_-]+)", b[:3000])
    cs = (cs or (m.group(1).decode() if m else "") or "utf-8").lower()
    cs = "cp949" if cs in ("euc-kr", "ks_c_5601-1987", "euckr") else cs
    try:
        raw = b.decode(cs, "replace")
    except LookupError:
        raw = b.decode("utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    return re.sub(r"\s+", "", html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw)))


def core_name(name):
    return re.sub(r"㈜|\(주\)|주식회사|유한회사|\(유\)|\s", "", name)


def fetch():
    tally = {}
    for r in rows():
        if r["check_mode"] == "browser":
            st = "MANUAL"
            tally[st] = tally.get(st, 0) + 1
            print(f"{st:13} {r['registry_no']:>4} {r['name']}  (open the link in a browser)", flush=True)
            continue
        try:
            t = text_of(r["notice_url"])
            if NONSENSE in t:
                st = "INVALID"
            elif len(t) < 300:
                st = "UNCHECKED"
            else:
                need = [c.replace(" ", "") for c in r["custodian"].split(";") if c.strip()]
                rest = r["method_as_written"].replace(" ", "")
                for m in METHODS:
                    if m in rest:
                        rest = rest.replace(m, "")
                        need.append(m)
                need += [p for p in re.findall(r"\d+(?:\.\d+)?%", r["share_stated"])]
                named = any(x.replace(" ", "") in t for x in r["name_on_page"].split(";") if x) or core_name(r["name"]) in t
                missing = [x for x in need if x not in t and not (x.endswith("%") and f"100분의{x[:-1]}" in t)]
                st = "STILL_STATES" if named and not missing else "DIFFERENT"
                if st == "DIFFERENT" and "-v" in sys.argv:
                    print("   missing:", missing if named else ["firm name"] + missing)
        except Exception:
            st = "UNCHECKED"
        tally[st] = tally.get(st, 0) + 1
        if st == "INVALID":
            FAIL.append(f"nonsense control found on row {r['registry_no']}")
        print(f"{st:13} {r['registry_no']:>4} {r['name']}", flush=True)
        time.sleep(1)
    print("fetch summary:", tally)


if __name__ == "__main__":
    offline()
    if "--fetch" in sys.argv:
        fetch()
    if FAIL:
        print("FAILED:\n  " + "\n  ".join(FAIL))
        sys.exit(1)
    print("OK")
