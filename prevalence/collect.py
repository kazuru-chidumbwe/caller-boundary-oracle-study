#!/usr/bin/env python3
"""Prevalence study (see DESIGN.md): collect code-search hits, fetch the files, classify per repository.

    python -I collect.py <private_dir> [channel ...]

Search hits, fetched files and per-repository labels go to <private_dir> (never published: DESIGN.md, Ethics).
Aggregates go to out/. Uses the GitHub REST code search through the authenticated gh CLI (10 requests/minute).
"""
from __future__ import annotations

import json, math, random, re, subprocess, sys, time, urllib.request, urllib.parse, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261212
SAMPLE_MAX = 200
SIZE_STRATA = [(0, 999), (1000, 2999), (3000, 5999), (6000, 9999), (10000, 19999), (20000, 39999),
               (40000, 79999), (80000, 159999), (160000, 384000)]
SELF_OWNERS = {"kazuru-chidumbwe"}  # the author's own repositories (HushProbe, study, forks)
SEARCH_GAP = 6.5  # seconds between code-search requests (limit 10/minute)

EXCL_TEST = re.compile(r"(^|/)(test|tests|spec|__tests__|testing)/|_test\.go$|\.test\.|\.spec\.", re.I)
EXCL_VENDOR = re.compile(r"(^|/)(vendor|third_party|third-party|thirdparty|node_modules|deps|external|extern)/", re.I)
EXAMPLE = re.compile(r"(^|/)(examples?|samples?|demo|docs?)/", re.I)

CH = {
    "C1": dict(
        filt=[r"gmrtd/gmrtd", r"\.ReadDocument\s*\("],
        signal=r"\b(ChipAuthErr|ActiveAuthErr|ChipAuthResult|ActiveAuthResult)\b",
        repo_signal_terms=["ChipAuthErr", "ActiveAuthErr", "ChipAuthResult", "ActiveAuthResult"],
        own=re.compile(r"^gmrtd/", re.I), own_path=None, lang="language:Go",
        copy=r"func\s*\([^)]*\)\s*ReadDocument\s*\("),
    "C2": dict(
        filt=[r"NFCPassportReader", r"\breadPassport\s*\("],
        signal=r"\b(activeAuthenticationPassed|chipAuthenticationStatus|PACEStatus)\b",
        repo_signal_terms=["activeAuthenticationPassed", "chipAuthenticationStatus", "PACEStatus"],
        own=re.compile(r"/NFCPassportReader$", re.I), own_path=re.compile(r"(^|/)Sources/NFCPassportReader/|(^|/)NFCPassportReaderApp/"),
        copy=r"class\s+(PassportReader|NFCPassportModel)\b",
        lang="language:Swift"),
    "C3": dict(
        filt=[r"go-webauthn/webauthn", r"\.(ValidateLogin|FinishLogin|ValidateDiscoverableLogin|FinishDiscoverableLogin)\s*\("],
        signal=r"\bCloneWarning\b",
        repo_signal_terms=["CloneWarning"],
        own=re.compile(r"^(go-webauthn|duo-labs)/webauthn$", re.I), own_path=re.compile(r"(^|/)webauthn/(login|registration)\.go$"),
        copy=r"func\s*\([^)]*\*WebAuthn\)\s*(ValidateLogin|FinishLogin|ValidateDiscoverableLogin|FinishDiscoverableLogin)\s*\(|CloneWarning\s+bool",
        lang="language:Go"),
    "C4": dict(
        filt=[r"rejectUnauthorized\s*[:=]\s*false"],
        signal=r"\.authorized\b|\bauthorizationError\b",
        repo_signal_terms=["authorizationError", "\"socket.authorized\"", "\"tlsSocket.authorized\"", "\"conn.authorized\"", "\"client.authorized\""],
        own=re.compile(r"^nodejs/node$", re.I),
        own_path=re.compile(r"(^|/)(dist|build|bundle|lib/_tls_wrap\.js)(/|$)|\.min\.js$|\.bundle\.js$", re.I),
        copy=r"this\.authorized\s*=|\.authorizationError\s*=\s*",
        lang=None),
    "C5": dict(
        filt=[r"SSL(_CTX)?_set_verify\s*\([^;]*SSL_VERIFY_NONE", r"SSL_connect\s*\(|SSL_set_connect_state\s*\("],
        signal=r"\bSSL_get_verify_result\s*\(",
        repo_signal_terms=["SSL_get_verify_result"],
        own=re.compile(r"/(openssl|libressl|boringssl|aws-lc|quictls)$", re.I),
        own_path=re.compile(r"(^|/)(openssl|libressl|boringssl|aws-lc|quictls)[^/]*/|(^|/)apps/s_client\.c$|(^|/)ssl/", re.I),
        copy=r"long\s+SSL_get_verify_result\s*\(\s*const\s+SSL",
        lang=None),
    "C6": dict(
        filt=[r"mbedtls_ssl_conf_authmode\s*\([^;]*MBEDTLS_SSL_VERIFY_OPTIONAL"],
        signal=r"\bmbedtls_ssl_get_verify_result\s*\(",
        repo_signal_terms=["mbedtls_ssl_get_verify_result"],
        own=re.compile(r"/(mbedtls|tf-psa-crypto)$", re.I),
        own_path=re.compile(r"(^|/)(mbedtls|mbed-tls|polarssl)[^/]*/|(^|/)programs/(ssl|x509)/|(^|/)library/ssl", re.I),
        copy=r"uint32_t\s+mbedtls_ssl_get_verify_result\s*\(\s*const",
        lang=None),
    "C7": dict(
        filt=[r"gnutls_init\s*\([^;]*GNUTLS_CLIENT", r"gnutls_handshake\s*\("],
        neg=r"gnutls_session_set_verify_cert",
        signal=r"\bgnutls_certificate_verify_peers[23]?\s*\(",
        repo_signal_terms=["gnutls_certificate_verify_peers3", "gnutls_certificate_verify_peers2", "gnutls_certificate_verify_peers"],
        own=re.compile(r"/gnutls$", re.I),
        own_path=re.compile(r"(^|/)gnutls[^/]*/|(^|/)src/cli\.c$|(^|/)doc/examples/", re.I),
        copy=r"int\s+gnutls_certificate_verify_peers[23]?\s*\(\s*gnutls_session_t",
        lang=None),
}


def gh_search(q: str, page: int = 1, per_page: int = 100) -> dict:
    for attempt in range(6):
        r = subprocess.run(["gh", "api", "-X", "GET", "search/code", "-f", f"q={q}", "-f", f"per_page={per_page}",
                            "-f", f"page={page}"], capture_output=True, text=True, encoding="utf-8")
        time.sleep(SEARCH_GAP)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if "rate limit" in (r.stdout + r.stderr).lower() or "403" in r.stderr or "secondary" in r.stderr.lower():
            time.sleep(60 * (attempt + 1))
            continue
        if "422" in r.stderr:
            return {"total_count": 0, "items": [], "error": r.stderr[:200]}
        time.sleep(10)
    raise RuntimeError(f"search failed: {q} p{page}: {r.stderr[:300]}")


def hits_for_query(q: str, log: list, rng: random.Random) -> list:
    first = gh_search(q, 1, 1)
    total = first.get("total_count", 0)
    items = []
    if total <= 1000:
        for p in range(1, math.ceil(total / 100) + 1):
            items += gh_search(q, p)["items"]
        log.append({"query": q, "total": total, "mode": "enumerated", "got": len(items)})
        return items
    for lo, hi in SIZE_STRATA:
        sq = f"{q} size:{lo}..{hi}"
        t = gh_search(sq, 1, 1).get("total_count", 0)
        if t == 0:
            log.append({"query": sq, "total": 0, "mode": "stratum", "page": None, "got": 0}); continue
        if t <= 1000:
            got = []
            for p in range(1, math.ceil(t / 100) + 1):
                got += gh_search(sq, p)["items"]
            log.append({"query": sq, "total": t, "mode": "stratum-enumerated", "got": len(got)})
        else:
            page = rng.randint(1, 10)
            got = gh_search(sq, page)["items"]
            log.append({"query": sq, "total": t, "mode": "stratum-random-page", "page": page, "got": len(got)})
        items += got
    return items


def raw_url(it: dict) -> tuple[str, str]:
    full = it["repository"]["full_name"]
    m = re.search(r"/blob/([0-9a-f]{40})/", it["html_url"])
    ref = m.group(1) if m else urllib.parse.parse_qs(urllib.parse.urlparse(it["url"]).query).get("ref", ["HEAD"])[0]
    return f"https://raw.githubusercontent.com/{full}/{ref}/{urllib.parse.quote(it['path'])}", ref


def fetch(url: str, cache: Path) -> str | None:
    f = cache / (hashlib.sha256(url.encode()).hexdigest() + ".txt")
    if f.exists():
        return f.read_text(encoding="utf-8", errors="replace")
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "prevalence-study"}), timeout=30) as r:
                t = r.read(400_000).decode("utf-8", errors="replace")
            f.write_text(t, encoding="utf-8")
            return t
        except Exception:
            time.sleep(3)
    return None


def wilson(k: int, n: int) -> list:
    if n == 0:
        return [None, None]
    z = 1.959964; p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def excluded_path(cfg: dict, it: dict) -> str | None:
    full, path = it["repository"]["full_name"], it["path"]
    if it["repository"].get("private") or full.split("/")[0].lower() in SELF_OWNERS:
        return "self"
    if cfg["own"].search(full) or (cfg["own_path"] and cfg["own_path"].search(path)):
        return "own"
    if EXCL_TEST.search(path):
        return "test"
    if EXCL_VENDOR.search(path):
        return "vendor"
    return None


def repo_reads(cfg: dict, full: str, cache: Path) -> bool:
    """R_repo: a non-excluded file of the repository, not a copy of the library, contains the signal."""
    for term in cfg["repo_signal_terms"]:
        res = gh_search(f"{term} repo:{full}", 1, 100)
        for it in res.get("items", []):
            if excluded_path(cfg, it):
                continue
            text = fetch(raw_url(it)[0], cache)
            if text and re.search(cfg["signal"], text) and not re.search(cfg["copy"], text):
                return True
    return False


def run_channel(cid: str, queries: list, priv: Path, out: Path) -> dict:
    cfg = CH[cid]; rng = random.Random(f"{SEED}-{cid}")
    cache = priv / "files"; cache.mkdir(parents=True, exist_ok=True)
    log, items = [], []
    hits_file = priv / f"{cid}-hits.json"
    if hits_file.exists():  # hits collected earlier the same day are reused (DESIGN.md change log)
        items = json.loads(hits_file.read_text(encoding="utf-8"))
        log.append({"reused_hits": str(hits_file.name), "items": len(items)})
    else:
        for q in queries:
            items += hits_for_query(q, log, rng)
        hits_file.write_text(json.dumps(items, indent=0), encoding="utf-8")
    repos: dict[str, dict] = {}
    excluded = {"self": 0, "test": 0, "vendor": 0, "own": 0, "nofilter": 0, "fetchfail": 0, "neg": 0, "copy": 0}
    seen = set()
    for it in items:
        full, path = it["repository"]["full_name"], it["path"]
        if (full, path) in seen:
            continue
        seen.add((full, path))
        why = excluded_path(cfg, it)
        if why:
            excluded[why] += 1; continue
        url, ref = raw_url(it)
        text = fetch(url, cache)
        if text is None:
            excluded["fetchfail"] += 1; continue
        if not all(re.search(p, text) for p in cfg["filt"]):
            excluded["nofilter"] += 1; continue
        if cfg.get("neg") and re.search(cfg["neg"], text):
            excluded["neg"] += 1; continue
        if re.search(cfg["copy"], text):
            excluded["copy"] += 1; continue
        r = repos.setdefault(full, {"files": [], "r_file": False, "example_only": True})
        reads = bool(re.search(cfg["signal"], text))
        r["files"].append({"path": path, "ref": ref, "reads": reads, "example": bool(EXAMPLE.search(path))})
        r["r_file"] |= reads
        r["example_only"] &= bool(EXAMPLE.search(path))
    pop = sorted(repos)
    sample = pop if len(pop) <= SAMPLE_MAX else sorted(random.Random(f"{SEED}-{cid}-sample").sample(pop, SAMPLE_MAX))
    for full in sample:
        repos[full]["r_repo"] = repos[full]["r_file"] or repo_reads(cfg, full, cache)
    labels = {k: repos[k] for k in sample}
    (priv / f"{cid}-labels.json").write_text(json.dumps(labels, indent=1), encoding="utf-8")
    n = len(sample); kf = sum(labels[k]["r_file"] for k in sample); kr = sum(labels[k]["r_repo"] for k in sample)
    ne = [k for k in sample if not labels[k]["example_only"]]
    agg = {
        "channel": cid, "date": time.strftime("%Y-%m-%d"), "queries": queries, "search_log": log,
        "hits": len(items), "unique_files": len(seen), "excluded": excluded,
        "population_repos": len(pop), "sampled_repos": n, "sampled": len(pop) > SAMPLE_MAX,
        "r_file": kf, "r_file_pct": round(100 * kf / n, 1) if n else None, "r_file_wilson95": wilson(kf, n),
        "r_repo": kr, "r_repo_pct": round(100 * kr / n, 1) if n else None, "r_repo_wilson95": wilson(kr, n),
        "non_example_repos": len(ne), "r_repo_non_example": sum(labels[k]["r_repo"] for k in ne),
    }
    (out / f"{cid}.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    return agg


def main() -> None:
    priv = Path(sys.argv[1]); priv.mkdir(parents=True, exist_ok=True)
    out = HERE / "out"; out.mkdir(exist_ok=True)
    queries = json.loads((HERE / "queries.json").read_text(encoding="utf-8"))
    for cid in (sys.argv[2:] or list(queries)):
        a = run_channel(cid, queries[cid], priv, out)
        print(cid, "pop", a["population_repos"], "n", a["sampled_repos"], "R_file", a["r_file"], a["r_file_pct"],
              "R_repo", a["r_repo"], a["r_repo_pct"], "excl", a["excluded"], flush=True)


if __name__ == "__main__":
    main()
