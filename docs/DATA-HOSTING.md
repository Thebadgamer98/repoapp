# Hosting map and article data outside the app

## Today
- Map tiles: 321 files (about 229 MB) plus `index.json` on the GitHub release `mapdata`. The app downloads a tile the first time you zoom into it and keeps it.
- Articles: bundled inside the APK (`assets/`); a new article means a new app build (about 3 minutes, one tap to update in the app).

## Options
| | Cost | Effort for William | Good | Bad |
|---|---|---|---|---|
| GitHub releases (now) | free | none | already works, versioned, no accounts | 2 GB per file cap, GitHub can rate-limit big bursts, repo must stay public for no-login downloads |
| Cloudflare R2 + public URL | free to 10 GB, no egress fees | one-time ~10 min account + bucket | fast worldwide CDN, scales to 1000s of users | a Cloudflare account (the feedback relay needs one anyway) |
| NAS / Raspberry Pi | free (electricity) | one-time install | fully yours, no limits, works on home Wi-Fi | only on while the NAS is on; away from home needs a tunnel; you maintain it |
| PMTiles over HTTP range requests | same host as above | none extra | one file for the whole world, app fetches only the bytes it views | needs an app-side reader and a rebuild of the data pipeline; not worth it until tiles are >1 GB |

## Recommendation
1. **Keep GitHub releases as the default.** It works and costs nothing. Fixing the "missing tile" bug did not need a new host.
2. **Add the app's configurable data server (done in this PR: Settings > Data server).** The app asks the server for `index.json` and `t_<lon>_<lat>.bin`, the same layout as the release. Empty = GitHub.
3. **Use the NAS as an optional home mirror**, not the only source: fast and offline-friendly at home, GitHub when away. Remote access later via Tailscale (free): install it on the NAS and the phone and use the NAS's Tailscale address in the setting. Do not open router ports.
4. **If the app ever gets many users, move the default to Cloudflare R2** (change one URL). Skip PMTiles for now.
5. **Article updates later:** publish `articles/manifest.json` (id, version, size) beside the tiles, and let the app fetch changed articles on Wi-Fi. This is a bigger change (articles are currently compiled into assets), so it should be its own task once you want to add articles without releasing a new app.

## NAS setup (if you want it)
Needs Docker (Synology Container Manager, QNAP, Unraid and Raspberry Pi OS all have it).
1. Make a folder, put `tools/selfhost/docker-compose.yml` and `sync.sh` in it.
2. Run `./sync.sh` once (downloads about 230 MB) and again whenever new tiles are published (add to the NAS scheduler weekly).
3. Run `docker compose up -d`. Check `http://<nas-ip>:8080/index.json` opens in a browser on your phone.
4. In the app: Settings > Data server > `http://<nas-ip>:8080/`. Tap Save. Use default to switch back.
The app now allows plain `http://` so a home server works without certificates (all other traffic stays https). Only enter addresses you trust.
