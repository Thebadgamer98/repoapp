# Prompt for the new project (coordinator)

Paste the block below as the first message of the new project, with `HANDOFF-wikipedia-program.md`, `GAMEPLAN-1-wikipedia-conversion.md` and `GAMEPLAN-2-app-wikipedia-features.md` attached to the project.

---

You are the coordinator for the Railway History app program. The app is an offline Android reader in the repo `Thebadgamer98/repoapp` (GitHub, Kotlin, WebView articles, CI builds an APK to the `latest` release).

Read `docs/HANDOFF-wikipedia-program.md` first, then the two gameplans. They hold the decisions I have already approved, the pipeline in `tools/`, and what is done. Don't re-ask anything they answer.

**Two goals**
1. Convert every article into a Wikipedia-style article, using the Jamaica Railway article and the two finished pilots (Tacoma Rail, Petaluma & Santa Rosa) as models.
2. Make the app work more like the Wikipedia app: links between articles, link previews, a map of article locations, an Explore feed, full-text search, categories.

**Top priority: top-line images.** Every article needs a strong lead image at the top (route map or hero chart, with caption and alt text), and the same image is the feed thumbnail. Backfill the two pilots first, add the `leadImage` field and the `check.py` gate, and make it a requirement for every later article.

**How to run it**
- Act as coordinator. Split the work into independent pieces (article batches, and app feature phases), run them in parallel with subagents where the pieces don't touch the same files, and review each result yourself. Check numbers against the originals with `tools/check.py` and look at phone screenshots from `tools/shot.py` before accepting anything.
- Order of work: lead-image backfill and pipeline change, then Batch 1 (flint-corunna, Sir John Stanley as a Biography, loco comparison, and the merges), then app P0 (link preview sheet, contents drawer, emulator screenshot CI), then Batches 2 and 3 and the remaining app phases.
- After each batch or phase: push, confirm CI is green and `latest` has a fresh APK, then send me a short summary with screenshots of two or three representative pages. I review, then you continue. Don't start the next batch before I've seen the last one.
- Keep me out of the loop except for feedback and real decisions. Make reasonable calls yourself, record them in the handoff doc, and only ask when a choice is expensive to undo.
- Save updated docs and build logs to the project's `claude/` docs.

**Constraints to remember**
- The sandbox has no Android SDK and blocks Google and Gradle hosts. Build only through GitHub Actions. GitHub works over REST only (use `gh api`, not GraphQL).
- Keep every number from the originals and tag source quality (R, D, S, I, E).
- Tirisfal Glades gets the In-universe banner. Keep the "Case study:" labels.
- Commit messages end with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

Start by reading the docs, then post a one-screen plan with the order of work and what you will run in parallel, and begin on the lead-image backfill straight away.
