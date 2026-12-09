# CI guidelines

Workflow: `.github/workflows/build.yml`. Keep this page short and update it when the workflow changes.

## What each change triggers

| Change | Build + publish APK | Emulator screenshots | Voice smoke tests (Kokoro/Piper) |
|---|---|---|---|
| Docs, `content/`, `tools/`, gameplans (push to main) | no run | no | no |
| Article assets only (`app/src/main/assets`) | yes | no | no |
| App code, resources, manifest (`app/src/main/java`, `res`) | yes | yes | no |
| Voice code (`Kokoro*`, `Piper*`, `Tts*`, sherpa), gradle files, `ci/`, the workflow | yes | yes | yes |
| Pull request touching `app/`, `ci/` or the workflow | build only, never published | yes | same rules as above |
| Manual run (workflow_dispatch) | yes | yes | yes |
| Commit message (push) or PR title containing `[skip-screens]` | yes | no | no |
| Same, containing `[skip-voice]` | yes | per rules above | no |

A separate `mapdl` job (`ci/mapdl.sh`) runs a real map download on an emulator (swipe away, screen off, process kill, offline, notification buttons, force-stop). It runs only when a file whose name contains `MapDownload` or `ci/mapdl.sh` changes (or on a manual run), even with `[skip-screens]`. Results: `mapdl` artifact and run summary.

## Target times

- Build + publish: under 3 minutes. This is what William waits for; the APK is on the `latest` release as soon as it finishes.
- Screenshots: about 10 minutes, runs after publishing and never delays it.
- Voice smoke tests: add about 5 to 10 minutes (real model downloads). Only when voice code changed.

If a normal run goes well past these, find out why before adding more steps.

## Rules for threads pushing to main

1. Push content-only work (assets) in as few pushes as you can; each one publishes a build.
2. Don't touch `app/**` just to re-trigger CI. Use workflow_dispatch if you really need a rebuild.
3. Put new emulator checks in `ci/screens.sh`, behind the cheapest rule that still covers them. Anything that downloads models or takes over a minute needs a path rule like the voice tests.
4. Never reorder things so a slow test runs before publishing. Publishing comes first.
5. Keep the release format: tag `latest`, title `Railway History (build N)`, N is the run number. The in-app updater parses it.
6. Publishing is serialised (group `build-latest`); a newer queued push replaces an older queued one. Screenshot runs are cancelled by a newer push to the same branch.
7. Review emulator results from the `ci-screens` branch or the `screens` artifact. A failed screenshot run does not block a release.

## World map data (`mapdata.yml`)

Manual workflow. Builds 10 x 10 degree map tiles with `tools/region.py tile` (Overture Maps + Meta HRSL population) and publishes them with `index.json` to the `mapdata` release; the app downloads a tile the first time the map is zoomed into it (`MapTiles.kt`). Takes a few hours (18 parallel jobs). Input `tiles` rebuilds only some tiles. It does not touch the `latest` release and does not run on pushes. The article region pack `app/src/main/assets/region-<id>.bin` (with the historic route) is built with `python3 tools/region.py <id>` and bundled.
