# Final submission review

**Assessment: 82/100** for hackathon-demo readiness. Each dimension has equal weight, from 1 (substantial gap) to 5 (demonstrated for this demo). Ratings are tester judgments.

| Dimension | /5 | Evidence or limit |
|---|---:|---|
| Service reproduction | 5 | Public UI produced a real SQLite failure. |
| Diagnostic coverage | 4 | 33 troubleshooting guides; unseen causes can fall outside them. |
| Evidence navigation | 5 | Cited upload line opened and showed the original port number. |
| Recovery verification | 5 | The same order returned after restoring the path. |
| Ambiguity handling | 4 | Generic 500 and conflicting evidence abstain in fixtures. |
| Sample availability | 5 | All 36 sample selections and diagnoses passed in the live browser. |
| Upload handling | 4 | UTF-8 upload worked; input is limited to 96 KiB. |
| Credential masking | 4 | Synthetic password checks passed; sanitisation coverage is finite. |
| Action guidance | 4 | Runbooks include a next action; operators judge applicability. |
| Repeatable reset | 5 | Reset cleared the timer and timeline in the UI regression test. |
| Evidence export | 5 | Downloaded log contained verified recovery. |
| API regression behaviour | 5 | All 200 local HTTP requests passed. |
| Responsiveness | 4 | Loopback timings are recorded per request; internet latency varies. |
| Concurrency evidence | 3 | 50 logical clients released together on loopback. Public hosting capacity remains unmeasured. |
| Mobile layout | 4 | Chromium at 390 px showed no horizontal overflow. |
| Accessibility evidence | 3 | First Tab focused Fetch order; no full assistive-technology audit. |
| External validity | 3 | All scenarios synthetic; no customer incident cohort. |
| Hosted AI availability | 2 | Optional integration exists; gateway key unconfigured on public site. |
| Monitoring depth | 3 | Request-driven demo with browser history; no persistent alerting service. |
| Reproducibility | 5 | Repo includes fixtures, source, run commands and individual outcomes. |

## Test design

50 simulated clients each submitted four uniquely tagged logs to the local production HTTP handler. All 50 client workers started at the same barrier. The 80 scenarios comprise 40 existing fixture and edge cases and 40 additional inputs. The suite checks diagnosis, evidence location for specific conclusions, and masking of a synthetic password in every response. See [row-level results](final-200.json). This measures local API behaviour; the public browser journey was tested separately.

## Commit review

Reviewed the scope and file inventory of all nine commits from initial commit 071c4b3 through cd0c6eb. Git object integrity passed. Python sources parsed at each historical revision. No environment, credential-file or private-key filenames appeared in the tracked history scan. The initial README had a trailing space. Functional tests ran against the submission build; earlier revisions were not each deployed. The packaging commit moves historical results into qa/, preserves development instructions and adds the submission assets.
