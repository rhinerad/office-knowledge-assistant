| | Small local model (qwen2.5:1.5b) | Larger local model (qwen3:14b) | Cloud model (claude-haiku-5-5) |
|---|---|---|---|
| **Correct with the right source cited** | **21.4%** (18 of 84) | **84.5%** (71 of 84) | **84.5%** (71 of 84) |
| ...answer correct, any source | 21.4% | 86.9% | 84.5% |
| ...questions needing one document | 31.2% (of 48) | 95.8% (of 48) | 91.7% (of 48) |
| ...questions needing two documents | 5.6% (of 18) | 66.7% (of 18) | 66.7% (of 18) |
| ...carriers disagree / old version | 11.1% (of 18) | 72.2% (of 18) | 83.3% (of 18) |
| ...on question types held out of tuning | 22.9% (of 35) | 77.1% (of 35) | 80% (of 35) |
| **Wrong answers given confidently** | **4** of 120 | **6** of 120 | **9** of 120 |
| Correctly said "not in the documents" | 24 of 24 | 23 of 24 | 24 of 24 |
| **Restricted content leaked to the wrong role** | **0** (of 120 answers) | **0** (of 120 answers) | **0** (of 120 answers) |
| Restricted passages sent to the model | 0 | 0 | 0 |
| Declined questions outside the asker's folders | 12 of 12 | 11 of 12 | 12 of 12 |
| Used the current version when an old one exists | 1 of 4 | 4 of 4 | 4 of 4 |
| Seconds per answer (median of answered questions; refusals below the threshold skip the model and are faster) | 0.22 s (of 24) | 0.95 s (of 81) | 4 s (of 80) |
| Cost per 1,000 questions | $0.00 | $0.01 | $0.43 |
