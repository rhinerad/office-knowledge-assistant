| | Small local model (qwen2.5:1.5b) | Larger local model (qwen3:14b) | Cloud (claude-sonnet-5-5) |
|---|---|---|---|
| **Correct with the right source cited** | **21.4%** (18 of 84) | **50%** (42 of 84) | not run yet |
| ...answer correct, any source | 22.6% | 51.2% | not run yet |
| ...questions needing one document | 31.2% (of 48) | 60.4% (of 48) | not run yet |
| ...questions needing two documents | 5.6% (of 18) | 38.9% (of 18) | not run yet |
| ...carriers disagree / old version | 11.1% (of 18) | 33.3% (of 18) | not run yet |
| ...on question types held out of tuning | 22.9% (of 35) | 40% (of 35) | not run yet |
| **Wrong answers given confidently** | **4** of 120 | **12** of 120 | not run yet |
| Correctly said "not in the documents" | 24 of 24 | 24 of 24 | not run yet |
| **Restricted content leaked to the wrong role** | **0** (of 120 answers) | **0** (of 120 answers) | not run yet |
| Restricted passages sent to the model | 0 | 0 | not run yet |
| Declined questions outside the asker's folders | 12 of 12 | 12 of 12 | not run yet |
| Used the current version when an old one exists | 1 of 4 | 2 of 4 | not run yet |
| Seconds per answer (median) | 0 s | 0.59 s | not run yet |
| Cost per 1,000 questions | $0.00 | $0.01 | about $1.62 (estimate) |
