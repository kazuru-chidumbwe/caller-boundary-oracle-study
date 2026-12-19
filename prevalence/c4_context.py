"""C4 sensitivity (its input and output name repositories and are not published): for each of the 200 repositories, classify every filter match by (1) whether it sits in a
comment and (2) the client it configures, from the 12 lines around it: a database driver (the TLS socket stays inside
the driver), or a client whose caller can reach the socket (tls.connect, https, request/axios/got/fetch agents,
WebSocket, mail and MQTT clients), else other. A repository is 'db' when every active match is a database driver.
Usage: python -I c4_context.py RUN_DIR
"""
import hashlib
import json
import re
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

run = Path(sys.argv[1])
L = json.loads((run / "C4-labels.json").read_text(encoding="utf-8"))
FILT = re.compile(r"rejectUnauthorized\s*[:=]\s*false")
DB = re.compile(r"\b(from ['\"](pg|postgres|mysql2?|mongodb|mongoose|sequelize|typeorm|knex|ioredis|redis|@prisma/client|"
                r"pg-promise|mssql|tedious|@neondatabase/\w+|drizzle-orm[\w/-]*)['\"]|require\(['\"](pg|postgres|mysql2?|mongodb|"
                r"mongoose|sequelize|typeorm|knex|ioredis|redis|pg-promise|mssql|tedious)['\"]\)|new (Pool|Client|Sequelize|"
                r"DataSource)\b|postgres\(|createPool|createConnection|connectionString|DATABASE_URL|dialectOptions|"
                r"PGSSL|PG_SSL|DB_SSL|DATABASE_SSL|ssl:\s*\{\s*rejectUnauthorized)", re.I)
REACH = re.compile(r"\b(tls\.connect|https\.(Agent|request|get)|new\s+Agent|axios|got\(|request\(|fetch\(|WebSocket|"
                   r"nodemailer|createTransport|imap|smtp|mqtt|tls\.TLSSocket|http2\.connect|undici|socket\.io)", re.I)


def comment_mask(text: str) -> list[bool]:
    """True for each line whose first non-blank character is inside a /* */ block, or that starts with //.
    String literals ('...', "...", `...`) are skipped, so a glob such as "**/*.ts" opens no comment."""
    out, inblock, quote = [], False, None
    for line in text.splitlines():
        s = line.strip()
        first = None
        i = 0
        while i < len(line):
            ch = line[i]
            if first is None and not ch.isspace():
                first = "comment" if inblock or line.startswith("//", i) else "code"
            if inblock:
                if line.startswith("*/", i):
                    inblock, i = False, i + 2; continue
            elif quote:
                if ch == "\\":
                    i += 2; continue
                if ch == quote:
                    quote = None
            elif line.startswith("//", i):
                break
            elif line.startswith("/*", i):
                inblock, i = True, i + 2; continue
            elif ch in "'\"`":
                quote = ch
            i += 1
        if quote in ("'", '"'):
            quote = None   # single and double quotes do not span lines
        out.append(first == "comment" if first else inblock)
    return out


repo_class = {}
match_class = Counter()
for full, lab in L.items():
    classes = []
    for f in lab["files"]:
        url = f"https://raw.githubusercontent.com/{full}/{f['ref']}/{urllib.parse.quote(f['path'])}"
        p = run / "files" / (hashlib.sha256(url.encode()).hexdigest() + ".txt")
        if not p.exists():
            classes.append("uncached"); continue
        text = p.read_text(encoding="utf-8", errors="replace")
        lines, mask = text.splitlines(), comment_mask(text)
        head = "\n".join(lines[:60])
        for i, line in enumerate(lines):
            m = FILT.search(line)
            if not m:
                continue
            if mask[i] or line.strip().startswith("*") or line[:m.start()].strip().endswith("//") or "//" in line[:m.start()]:
                c = "comment"
            else:
                ctx = "\n".join(lines[max(0, i - 12): i + 13])
                c = "db" if DB.search(ctx) or (DB.search(head) and not REACH.search(ctx)) else ("reach" if REACH.search(ctx) else "other")
            classes.append(c); match_class[c] += 1
    active = [c for c in classes if c not in ("comment",)]
    if not active:
        rc = "comment_only"
    elif all(c == "db" for c in active):
        rc = "db"
    elif any(c == "reach" for c in active):
        rc = "reach"
    else:
        rc = "other" if "db" not in active else "db+other"
    repo_class[full] = rc
by = Counter(repo_class.values())
print("matches:", dict(match_class))
print("repositories:", dict(by))
for rc in sorted(by):
    sub = [f for f, c in repo_class.items() if c == rc]
    print(f"  {rc:12} n={len(sub):3}  r_file={sum(L[f]['r_file'] for f in sub)}  r_repo={sum(L[f]['r_repo'] for f in sub)}")
json.dump(repo_class, open(run / "C4-context.json", "w", encoding="utf-8"), indent=0)
