# Prevalence: do callers that choose a status-only setting read the status?

Materials of Section 6.3 and Table 6 of the paper. For one status-only setting in each of seven libraries, a GitHub
code search on 12 and 13 December 2026 found the public code that selects the setting, and each sampled repository
was checked for a read of the status the setting leaves.

| File | Content |
| --- | --- |
| `DESIGN.md` | Channels, corpus, measures, audit rule, ethics and the eight predictions, written before any search; the changes made after the audits, with their reasons |
| `queries.json` | The code-search queries of each channel |
| `collect.py` | Search, enumeration or stratified sampling, exclusions, the population filter, sampling and the R_file and R_repo labels |
| `c4_context.py` | Node.js: classes each match as a comment, a database driver or a client whose caller can reach the socket (the heuristic group of the C4 split) |
| `c5_client.py` | OpenSSL: classes each `SSL_VERIFY_NONE` call as client or server by its first argument |
| `units.py` | Copies of one project counted as one unit (matched files that share their last three path components) |
| `aggregates/C1.json` to `C7.json` | Per channel: date, queries, the search log (query, total, mode, page), hits, exclusions by reason, population, sample size, and the rates as collected with Wilson 95% intervals |
| `TABLE6.md` | The scored rates of Table 6 after the audits, the prediction outcomes and the copy check |
| `check_table6.py`, `TABLE6-CHECK.txt` | Recomputes every rate and interval of Table 6 from its counts and checks them against `aggregates/` |

The search hits, the fetched files and the per-repository labels are not published. A list of public projects that
switch off a certificate or authentication check and never read the result would point to weak code. The labels are
shared only with maintainers who ask about their own project. Rerunning `collect.py` with the authenticated GitHub CLI
(`gh`) gives the same procedure on the code as indexed on the day it is run; the scripts that read the labels need that run's
private directory.
