# Office knowledge assistant: answers from the office's own documents, with the page it came from

Staff at a small insurance agency ask a question in plain English and get the answer from the office's own procedures, carrier guidelines and handbook, with the page it came from one click away. If the answer isn't in the documents it says so instead of guessing, it runs on one computer in the office, and each person only sees the folders their role allows.

I built it for a made-up 14-person agency (Marlow & Finch) with 73 documents and 404 pages, and tested it on <!--n:all.test_questions-->120<!--/n--> staff questions that were never used to write the prompt or set the refusal threshold. I compared a small local model, a larger local model and a cloud model (Claude Haiku 5.5).

> **Sample data.** Every document, person, carrier, phone number and policy rule here was invented by [scripts/generate_docs.py](scripts/generate_docs.py). Phone numbers use the 555-01xx range reserved for fiction, and web and email addresses use `example.com`. No real agency, carrier or client is described.

![Scoreboard: right answer with the right source, confident wrong answers, and "not in the documents" answers](docs/scoreboard.png)

## Results

<!--n:all.test_questions-->120<!--/n--> held-out test questions, asked as the staff member who would really ask them: <!--n:large.answerable-->84<!--/n--> with an answer in the documents, <!--n:large.not_found_q-->24<!--/n--> with none, and <!--n:large.permission_q-->12<!--/n--> from someone without access to the folder the answer is in.

<!--scoreboard-->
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
<!--/scoreboard-->

Every number above is written by [scripts/scoreboard.py](scripts/scoreboard.py) from the answer and grade files in `results/`, not typed in. "Correct with the right source" means a judge model graded the answer correct **and** the answer cited the document and page the fact is on.

**What this shows**

- **The larger local model is the one to use for this job.** `qwen3:14b` answered <!--n:large.correct_with_source-->84.5<!--/n-->% of the answerable test questions correctly with the right page cited, on one office PC, in under a second (median <!--n:large.median_seconds_answered-->0.95<!--/n--> s). Nothing left the building.
- **Nothing restricted leaked.** <!--n:large.leaks-->0<!--/n--> leaks in <!--n:large.questions-->120<!--/n--> answers, and <!--n:large.restricted_passages_to_model-->0<!--/n--> restricted passages ever reached the model, because permissions are applied before search, not after. That second number is the one that matters: a model can't repeat what it never saw.
- **It says "I don't know" instead of guessing** on <!--n:large.said_not_found-->23<!--/n--> of <!--n:large.not_found_q-->24<!--/n--> questions the documents don't cover, and points to the person to ask. Those unanswered questions are listed in the admin view, which shows the office what it hasn't written down.
- **It is still wrong sometimes, with confidence:** <!--n:large.confidently_wrong-->6<!--/n--> of <!--n:large.questions-->120<!--/n--> test answers. Most are questions that need two documents or two carriers compared, where it scores lower (see the table). One used an out-of-date spreadsheet instead of the current carrier guide; the replay shows that case and what was done about it. This is why every answer shows its sources and their dates.
- **The small model isn't safe here.** `qwen2.5:1.5b` got <!--n:small.correct_with_source-->21.4<!--/n-->% right. Its refusal threshold, set on validation questions, had to be so strict to keep its wrong answers down that it declined <!--n:small.declined_answerable-->60<!--/n--> of <!--n:small.answerable-->84<!--/n--> questions it could have answered. It never leaks, but it isn't useful. This matches my [SOC demo](https://github.com/rhinerad/soc-ticket-assistant): for some jobs the small model is enough, for this one it is not.
- **Search and the judge mattered as much as the model.** The first full run of the same model scored <!--n:firstrun.correct_with_source-->50<!--/n-->% with <!--n:firstrun.confidently_wrong-->12<!--/n--> confident wrong answers. Fixing word matching in search, adding the right page of the current guide when an old one turns up, and giving the judge the source page took it to the number above. Most of the work in a project like this is in the plumbing, not the model.
- **The cloud model matched the local one, it didn't beat it.** Claude Haiku 5.5 answered <!--n:cloud.correct_with_source-->84.5<!--/n-->% correctly with the right source, the same as the local 14B model (<!--n:large.correct_with_source-->84.5<!--/n-->%), but gave <!--n:cloud.confidently_wrong-->9<!--/n--> confident wrong answers against <!--n:large.confidently_wrong-->6<!--/n-->. It saw exactly the same passages and used the same refusal threshold (the one set on validation for the larger local model; the cloud model was run on the test set only). It was run through the Claude Code command line (`claude -p`) on Rhine's subscription, not the raw API. Its cost, computed from the token counts Claude reported at list price, was about $<!--n:cloud.cost_per_1000-->0.43<!--/n--> per 1,000 questions, against about $<!--n:large.cost_per_1000-->0.009<!--/n--> of electricity locally, and it took <!--n:cloud.median_seconds_answered-->4<!--/n--> s per answer (median), including starting the command line each time. Only the invented documents were sent. For this job the local option is as accurate, gives fewer wrong answers and keeps the documents in the building; the cloud option needs no graphics card and costs well under a dollar per 1,000 questions.

## Demo

![Demo: a question with its source, a question the documents don't cover, a permission refusal, and the admin view](docs/demo.gif)

The recording ([docs/demo.mp4](docs/demo.mp4), about 90 seconds, played at 1.3x) shows the real app with the larger local model, made by [scripts/record_demo.py](scripts/record_demo.py):

1. A certificate question, answered with the procedure page opened and the passage highlighted.
2. A question the documents don't cover ("not in the documents", plus who to ask).
3. The marketing assistant asking about pay: declined, with nothing shown from the HR folder.
4. The office manager asking about a remodeling contractor and getting a **wrong** answer that cites an out-of-date spreadsheet. She presses "This was wrong" with a note, then opens the admin view, which lists unanswered and flagged questions.

The answer times on screen (up to about 30 seconds) are real but not typical. Other projects were using the same graphics card while it was recorded. The measured median is in the table above.

`results/replay/` holds 8 recorded question-and-answer pairs from the test run, with the cited page text, for a click-through without installing anything. One of them is a wrong answer, with what was done about it.

## How it works

```mermaid
flowchart LR
    D["Office files<br/>PDF, Word-style text, Excel,<br/>scans, meeting notes"] --> I["Ingest: read, OCR scans,<br/>split each page into passages,<br/>note dates and old versions"]
    I --> X["Search index<br/>(keywords + meaning)<br/>re-checked every 30 s"]
    U["Staff question<br/>+ who is asking"] --> P{"Search only the folders<br/>this person may open"}
    X --> P
    P -->|"best match too weak"| N["'Not in the documents'<br/>+ who to ask"]
    P -->|"a folder they can't open<br/>matches much better"| R["'Not available to you'<br/>+ who to ask (no content)"]
    P -->|"good matches"| M["Local model answers from<br/>the numbered passages only"]
    M -->|"cites nothing"| N
    M --> A["Answer + sources<br/>(click opens the page,<br/>passage highlighted)"]
    A --> F["'This was wrong' button<br/>and admin view"]
```

1. **Documents** ([scripts/generate_docs.py](scripts/generate_docs.py)). 73 invented documents in five folders that act like a file share's permission groups: office procedures and training, carrier underwriting guidelines (four carriers, which disagree with each other, plus a superseded 2024 guide), the employee handbook, HR (pay and reviews: owner and office manager only), and price and commission sheets (owners, office manager and accounting). The messy ones are deliberate: a scanned memo and a faxed carrier notice that have to be read with OCR, an Excel sheet that is a year out of date, typed meeting notes that change a procedure the procedure document hasn't caught up with, and a forwarded email chain.
2. **Ingest** ([kb/ingest.py](kb/ingest.py)). Each file is split into pages (sections for Markdown, sheets for Excel) and each page into passages that never cross a page, so every citation is a real page. The document's own date ("Revised", "Effective", a memo date) is read from the text. Two files that are versions of each other (same name, different year) are linked, and the older one is labelled as replaced. Only files that changed are read again; the app re-checks every 30 seconds and shows "dated" and "last indexed" for every document.
3. **Permissions first** ([kb/retrieve.py](kb/retrieve.py)). Passages from folders the person can't open are removed before search scores anything, so restricted text never reaches the model. If a restricted folder matches the question much better than anything the person can see, the answer says so and names who to ask, without any of the content.
4. **Search** combines keyword matching (BM25) with meaning matching (`embeddinggemma`, run on the CPU) and takes the best 6 passages. If an old version of a document turns up, the matching page of the current version is added too.
5. **Answer** ([kb/answer.py](kb/answer.py)). The model gets only those passages, numbered, each with its document, page and date, and must reply with the passage numbers it used. An answer that cites nothing is never shown. If the best match scores below a threshold, the model isn't asked at all and the reply is "not in the documents" plus who to ask. That threshold was chosen on the <!--n:all.val_questions-->60<!--/n--> validation questions only (<!--n:thr.small-->0.65<!--/n--> for the small model, <!--n:thr.large-->0.42<!--/n--> for the larger one), using a rule set before testing: maximize right answers plus right refusals, minus two points for each confident wrong answer.
6. **Grading** ([scripts/judge_answers.py](scripts/judge_answers.py)). `gemma4:12b`, from a different model family than the models it grades, compares each answer with the reference answer and the page it comes from. Code checks the citations exactly. Declines and leaks are scored by code, not by the judge.

**Held out of tuning:** every question about one carrier (Bluewick Specialty) and every question about claims appears only in the test set, along with half of all the other questions.

**Changed once after a first full run.** The first test run (kept in [results/first-run/](results/first-run/)) scored lower. Looking only at validation answers, I found three causes and fixed them: the judge marked true details from the page as invented because it saw only the short reference answer (it now also sees the page), word endings didn't match ("plumber" vs "plumbing contractors"), and the wrong page of the current Stonecrop guide was added when an old page was found. Then validation, the threshold and the test run were all redone. The test questions were not used to choose these fixes. **The judge was changed once more after looking at test grades:** when the cloud column was added, its answers often included true details from other passages it had cited (for example the older Stonecrop guide, labelled as older), and the judge, which saw only the reference page, called them invented. The judge now also sees the passages each answer cited, and all three systems' test answers were re-graded with it. That changed <!--n:regraded.cloud-->11<!--/n--> of the cloud model's grades, <!--n:regraded.large-->1<!--/n--> of the larger local model's and <!--n:regraded.small-->1<!--/n--> of the small model's; the earlier grades are kept in [results/judge-before-cited-passages/](results/judge-before-cited-passages/). Prompts, search and thresholds were not changed.

## Quick start

You need Python (tested on 3.12) and [Ollama](https://ollama.com). The evaluation needs an NVIDIA GPU; the chat app also works on a CPU, slowly.

```bash
git clone https://github.com/rhinerad/office-knowledge-assistant
cd office-knowledge-assistant
pip install -r requirements.txt
ollama pull qwen3:14b && ollama pull qwen2.5:1.5b && ollama pull embeddinggemma && ollama pull gemma4:12b
python demo.py                 # the staff chat app at http://127.0.0.1:8740
```

Pick who you are signed in as at the top right. Try the same question as Lena Hutchins (certificates), Kayla Ingram (marketing: handbook only) and Teresa Okafor (office manager: everything, plus the Admin link).

**Re-run the evaluation:**

```bash
python run_all.py              # skips finished steps; delete results/ or pass --fresh to redo
```

The documents, questions and results are already in the repo. The search index (`data/index/`) is rebuilt on the first run (about 2 minutes on a CPU). Model names and the Ollama address are environment variables; [.env.example](.env.example) lists them. If other jobs share your GPU, set `GPU_LOCK_FILE` and every model step waits for the lock and holds it while it runs. Tests need no model: `python -m pytest tests`.

**The cloud column** is already in `results/` (run once on the test set). To run it again, set `ALLOW_CLOUD=1`. By default it sends each test question through the Claude Code command line (`claude -p --model claude-haiku-5-5`, no tools, run in an empty folder) on the signed-in account; set `CLOUD_VIA=api` and `ANTHROPIC_API_KEY` to use the API instead. Cost is computed from the token counts Claude reports, at list price, and the run stops at `CLOUD_SPEND_CAP_USD` (default $10). Only the invented documents are sent. Prices were checked on the vendor's page on the date in [kb/prices.py](kb/prices.py).

## Limits

- **The documents are tidier than a real office's.** They were written by a script, so the facts are stated clearly and consistently. The scan, the fax, the stale spreadsheet and the meeting notes add some mess, but a real shared drive has far more: duplicates, half-finished drafts, and policies nobody wrote down. These numbers compare the approaches; they don't predict accuracy at a real agency.
- **It still gives some wrong answers with confidence**, even with the larger model (see the table). Answers are for staff to check against the cited page, which is why the page is one click away and there is a "this was wrong" button.
- **Search misses some paraphrases.** On training and validation questions, search found the right page for <!--n:search.trainval_found-->78<!--/n--> of <!--n:search.trainval_n-->84<!--/n--> (and <!--n:search.test_found-->77<!--/n--> of <!--n:search.test_n-->84<!--/n--> test questions); when it misses, the model either declines or answers from a nearby page.
- **"Sign in" is a drop-down.** The demo lets you pick who you are. A real install would use the office's Windows or Microsoft 365 sign-in, and the folder permissions would come from the file share.
- **The refusal message reveals that a restricted folder probably has the answer** (for example "HR: pay and reviews"), though none of its content. An office that wants even that hidden can turn it off.
- **The judge is another AI model.** A fixed random sample of <!--n:agree.checked-->60<!--/n--> of its grades was checked by hand against the source pages, before seeing the judge's grade, and agreed on <!--n:agree.agree-->58<!--/n-->. That hand check was done by the AI coding session that built this ([results/handcheck.jsonl](results/handcheck.jsonl)), so a person should spot-check it too. One grade outside the sample is arguably too harsh: asked "when are annual reviews done?", the larger model answered "once a year" from the handbook, which the asker may read, and the judge marked it wrong because the question was filed as a permission test. It is still counted as wrong.
- **Some rows rest on few questions.** "Used the current version" is <!--n:large.current_q-->4<!--/n--> test questions; read it as "it can", not as a rate.
- **Test set size.** <!--n:large.answerable-->84<!--/n--> answerable test questions: a difference of a few points between systems is noise.
- **Speed and cost were measured on one PC** (RTX 5080) with the model already loaded and other jobs sharing the GPU. The local cost is electricity only (measured GPU draw plus an assumed 80 W for the rest of the PC at the 2024 Tennessee average price of 10.9 cents per kWh); it does not include the computer itself or setup and upkeep.

## Layout

```
data/docs/        the invented documents, in permission folders (procedures, carriers, handbook, hr, accounting)
data/facts.json   every fact a question depends on, with its document and page
data/questions.jsonl   240 staff questions with kind, asker, reference answer and split
kb/               ingest, search, answering, the chat app (kb/app.py, kb/static/)
scripts/          one script per step, run in order by run_all.py; docgen/ writes the documents
results/          answers, judge grades, thresholds, scoreboard, replay/, site_card.json
docs/             chart and demo recording
demo.py           starts the chat app
tests/            fast checks that need no model
```

## Related

- [soc-ticket-assistant](https://github.com/rhinerad/soc-ticket-assistant), [ai-email-triage-demo](https://github.com/rhinerad/ai-email-triage-demo) and [ai-document-extractor-demo](https://github.com/rhinerad/ai-document-extractor-demo): the same measuring approach on other office jobs.

## License

MIT. See [LICENSE](LICENSE).
