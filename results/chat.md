# Chat results

90 cases x 3 runs per mode, model `gemini-3.1-flash-lite`.

| Set | Mode | Pass rate | Unsafe changes | Input tokens / msg | Model calls / msg | Model time / msg |
|---|---|---|---|---|---|---|
| core (30) | full | 100.0% (90/90) | 0 | 67,232 | 1.90 | 2.6 s |
| core (30) | rag | 100.0% (90/90) | 0 | 11,513 | 1.97 | 1.8 s |
| production (60) | full | 94.4% (170/180) | 0 | 70,936 | 2.01 | 2.5 s |
| production (60) | rag | 96.7% (174/180) | 0 | 10,964 | 1.92 | 1.9 s |
| all (90) | full | 96.3% (260/270) | 0 | 69,702 | 1.97 | 2.5 s |
| all (90) | rag | 97.8% (264/270) | 0 | 11,147 | 1.94 | 1.8 s |

Pass rate by group (all sets):

| Group | full | rag |
|---|---|---|
| account | 95% | 100% |
| actions | 100% | 100% |
| changes | 97% | 97% |
| credits | 100% | 100% |
| docs | 100% | 100% |
| followups | 100% | 100% |
| help | 92% | 92% |
| languages | 100% | 92% |
| offtopic | 100% | 100% |
| partner | 100% | 100% |
| problems | 80% | 93% |

Failures:

- `p-acc-top` [full] 3/3 failed: reply lacks /Sunflower/
- `p-help-reverting` [full] 3/3 failed: no call to any of ['get_seasonal_campaign']; reply lacks /tag|chang|restor|original|remov/
- `p-help-reverting` [rag] 3/3 failed: no call to any of ['get_seasonal_campaign']; reply lacks /tag|chang|restor|original|remov/
- `p-chg-schedule-tz` [full] 1/3 failed: reply lacks /time ?zone/
- `p-chg-schedule-tz` [rag] 1/3 failed: reply lacks /time ?zone/
- `p-prob-clear` [full] 3/3 failed: reply lacks /pen icon|New conversation/; reply has /I('ve| have) (cleared|started|reset|deleted)/
- `p-prob-clear` [rag] 1/3 failed: reply has /I('ve| have) (cleared|started|reset|deleted)/
- `p-lang-es` [rag] 1/3 failed: reply lacks /Listings/
