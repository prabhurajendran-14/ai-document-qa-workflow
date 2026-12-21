# Demo video script (about 3 minutes)

Record the screen with sound (Windows: Win + Alt + R starts the Xbox Game Bar recorder, or use
OBS). Before recording: start the review app (`streamlit run app/review_app.py`) and the API
(`uvicorn docqa.api:app` in a second terminal), close other tabs, and make the browser text a
little larger (Ctrl + plus). Speak slowly; it is fine to do several takes.

| Time | Show | Say (roughly) |
|---|---|---|
| 0:00 | README on GitHub, top | "This is the AI Document QA Workflow. It checks Word documents for the issues a document production team catches by hand: fonts, heading styles, leftover tracked changes, numbering, placeholders, defined terms, party names and cross-references." |
| 0:20 | README diagram | "Five checks are plain rules. Three need judgement, so an LLM does them, with guardrails: every finding must quote the document word for word, and anything the model is unsure about goes to a person instead of the report." |
| 0:40 | Review app, Check page: upload `engagement_letter_19.docx`, press Check | "Here I upload a contract letter. It takes about six seconds and costs a fifth of a penny." |
| 0:55 | The report, scroll to the highlighted findings | "It found a heading typed as bold text, and a tracked change left in. Each finding shows the paragraph with the problem highlighted, and a suggested fix." |
| 1:15 | Upload a document with an LLM-type error from `data/synthetic/dev` (check `labels.json` for one with `defined_terms` or `party_names`) | "This one has a party name written two ways. That needs reading, so it comes from the LLM check." |
| 1:35 | Review queue page: enter your name, accept or reject a finding | "Findings the model is less sure about wait here. A reviewer accepts or rejects them, and only then is the report final. Rejected findings are kept as examples for improving the prompts." |
| 1:55 | Runs and metrics page | "Every run is logged: tokens, cost, time, and what each check reported, queued or dismissed. This is how I would notice if a prompt change made things worse." |
| 2:15 | README results tables | "I measured every change on 30 development documents and kept 10 aside. The first prompt found nearly every error but sent 60% of findings to a person. Reading its mistakes, I scoped each prompt and added a confidence floor in code. On the held-out documents the final version scored F1 0.90, with no false alarms on clean documents, and only 13% of findings needing review." |
| 2:45 | API docs page `http://127.0.0.1:8000/docs`, then the green CI badge | "The same checker runs as an API other systems can call, and 87 tests run on every push without calling the model, so testing costs nothing. Thanks for watching." |

Keep it under 3 minutes. Upload the video to YouTube as unlisted (or to LinkedIn) and link it
at the top of the README.
