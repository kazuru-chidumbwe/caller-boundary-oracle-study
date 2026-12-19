"""C5 rule fix after the audit (13 Dec 2026), applied to the collected files only (no new search). Its input and output name repositories and are not published.
For each sampled C5 repository and each matched file (collector cache), every call that sets SSL_VERIFY_NONE is
classed by its first argument:
  client  - the argument is a context made with a *client_method, or an SSL object that the file passes to
            SSL_connect or SSL_set_connect_state, or an SSL object made with SSL_new from a client context;
  server  - the same with *server_method, SSL_accept or SSL_set_accept_state;
  unknown - neither can be told from the file (the hand reading decides).
Word boundaries: SSL_CTX_set_verify / SSL_set_verify and SSL_VERIFY_NONE must not be part of a longer name
(excludes wolfSSL_CTX_set_verify, CyaSSL_CTX_set_verify, WOLFSSL_VERIFY_NONE).
Output: JSON per repository {files: [{path, calls: [[line, arg, class]]}]} and a summary.
Usage: python -I c5_client.py RUN_DIR OUT.json"""
import hashlib
import json
import re
import sys
import urllib.parse
from pathlib import Path

run, out = Path(sys.argv[1]), Path(sys.argv[2])
labels = json.loads((run / "C5-labels.json").read_text(encoding="utf-8"))
CALL = re.compile(r"(?<![A-Za-z0-9_])SSL(?:_CTX)?_set_verify\s*\(\s*([^,;]+?)\s*,([^;]*?)(?<![A-Za-z0-9_])SSL_VERIFY_NONE(?![A-Za-z0-9_])", re.S)


def ident(expr: str) -> str:
    e = re.sub(r"\(\s*\w+\s*\*\s*\)", "", expr).strip()  # drop casts such as (SSL_CTX*)
    e = e.strip("&*() ")
    return e


def last(e: str) -> str:
    return re.split(r"->|\.", e)[-1]


def classify(text: str, arg: str) -> str:
    a = ident(arg)
    n = re.escape(last(a))
    acc = rf"(?:[\w\]\[]+(?:->|\.))*{n}"
    if re.search(rf"{acc}\s*=\s*(?:\([^)]*\)\s*)?SSL_CTX_new\s*\(\s*\w*client_method", text):
        return "client"
    if re.search(rf"{acc}\s*=\s*(?:\([^)]*\)\s*)?SSL_CTX_new\s*\(\s*\w*server_method", text):
        return "server"
    if re.search(rf"\bSSL_(?:connect|set_connect_state)\s*\(\s*(?:\([^)]*\)\s*)?{acc}\s*\)", text):
        return "client"
    if re.search(rf"\bSSL_(?:accept|set_accept_state)\s*\(\s*(?:\([^)]*\)\s*)?{acc}\s*\)", text):
        return "server"
    meth = set(re.findall(r"(\w+)\s*=\s*(?:\([^)]*\)\s*)?\w*client_method\s*\(", text))
    smeth = set(re.findall(r"(\w+)\s*=\s*(?:\([^)]*\)\s*)?\w*server_method\s*\(", text))
    for v in meth:
        if re.search(rf"{acc}\s*=\s*(?:\([^)]*\)\s*)?SSL_CTX_new\s*\(\s*{re.escape(v)}\s*\)", text):
            return "client"
    for v in smeth:
        if re.search(rf"{acc}\s*=\s*(?:\([^)]*\)\s*)?SSL_CTX_new\s*\(\s*{re.escape(v)}\s*\)", text):
            return "server"
    has_client = re.search(r"\bSSL_(?:connect|set_connect_state)\s*\(|\w*client_method\s*\(", text)
    has_server = re.search(r"\bSSL_(?:accept|set_accept_state)\s*\(|\w*server_method\s*\(|SSL_CTX_set_client_CA_list|SSL_CTX_use_PrivateKey", text)
    if has_client and not has_server:
        return "client (file)"
    return "unknown"


res, summary = {}, {"client": 0, "client (file)": 0, "server": 0, "unknown": 0, "no_call": 0}
for repo, lab in sorted(labels.items()):
    files = []
    for f in lab["files"]:
        url = f"https://raw.githubusercontent.com/{repo}/{f['ref']}/{urllib.parse.quote(f['path'])}"
        p = run / "files" / (hashlib.sha256(url.encode()).hexdigest() + ".txt")
        text = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        calls = []
        for m in CALL.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            calls.append([line, ident(m.group(1)), classify(text, m.group(1))])
        files.append({"path": f["path"], "calls": calls})
    classes = {c[2] for f in files for c in f["calls"]}
    verdict = "client" if "client" in classes else "client (file)" if "client (file)" in classes else "unknown" if "unknown" in classes else "server" if classes else "no_call"
    res[repo] = {"files": files, "verdict": verdict}
    summary[verdict] += 1
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print(summary)
