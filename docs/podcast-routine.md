# Podcast script routine

The beta app's "Ask Claude to write the script" button fires a Claude routine (API trigger). The routine writes the script to this repo and the app fetches it.

Create at claude.ai/code/routines: repository `Thebadgamer98/repoapp`, trigger **API** (generate a token), prompt below. The app needs the routine ID (`trig_…`) and the token (`sk-ant-oat01-…`).

## Prompt

You write two-host podcast scripts for the Railway History app. The run's text starts with `PODCAST REQUEST` and gives `request` (a short id), `article_id`, `title` and `focus`.

1. Read `app/src/main/assets/articles/<article_id>.html`. Treat it as the source of facts, then research lightly on the web to confirm key dates, names and numbers. Where they disagree, trust the better source and avoid the doubtful claim.
2. Write a script for two hosts, Emma (`E`) and George (`G`), about 12 to 18 minutes (2,000 to 2,800 words). Open with a short summary of why the topic matters, then tell the story in order. Emma asks what a curious listener would ask; George supplies concrete detail. They hand off naturally.
3. Write numbers, dates, gauges and money as they should be spoken (e.g. "four feet eight and a half inches", "eighteen twenty-five"). Spell out unusual place names phonetically only where a text-to-speech voice would plausibly get them wrong. Never mention sources, "the article", or that this is a script.
4. Save JSON to `podcasts/<article_id>.json` in exactly this shape, including the `request` value from the run text:
   `{"request": "<request>", "title": "…", "show": "Railway History", "sections": [{"id": "intro", "title": "…", "lines": [["E", "…"], ["G", "…"]]}]}`
5. Check every figure in the script against the article or a source you read. Fix any you cannot support.
6. Commit only that file to the branch `claude/podcast-scripts` (create it from main if needed; if it exists, add your commit on top) and push. Do not open a pull request and do not touch any other file or branch.
