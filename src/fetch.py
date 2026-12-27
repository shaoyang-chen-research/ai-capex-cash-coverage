"""Optional SEC snapshot fetch. Use a new directory and a contact User-Agent."""

import csv, gzip, hashlib, json, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

CIK = {
    "MSFT": 789019,
    "GOOGL": 1652044,
    "AMZN": 1018724,
    "META": 1326801,
    "ORCL": 1341439,
}
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
rows = []
for t, c in CIK.items():
    for kind, u in (
        ("facts", f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"),
        ("filings", f"https://data.sec.gov/submissions/CIK{c:010d}.json"),
    ):
        time.sleep(1)
        r = urllib.request.urlopen(
            urllib.request.Request(
                u, headers={"User-Agent": sys.argv[2], "Accept-Encoding": "gzip"}
            ),
            timeout=90,
        )
        b = r.read()
        b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        j = json.loads(b)
        assert int(j["cik"]) == c
        f = out / f"{t}.{kind}.json"
        f.write_bytes(b)
        rows.append(
            [
                f.name,
                len(b),
                hashlib.sha256(b).hexdigest(),
                datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ"),
                u,
            ]
        )
        print(*rows[-1][:4], j.get("entityName") or j.get("name"))
with open(out / "sources.csv", "w", newline="") as f:
    csv.writer(f).writerows([["file", "bytes", "sha256", "fetched", "address"], *rows])
