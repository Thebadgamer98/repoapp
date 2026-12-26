# Podcasts in the beta app

`PodcastActivity` fires a Claude routine (API trigger) that commits `podcasts/<id>.json` to the branch `claude/podcast-scripts`. `PodcastWorker` picks the script up from GitHub (matching the `request` code), voices it with Google Chirp 3 HD and saves an `.m4a` on the phone. The scripts are public, because this repository is.

- Routine prompt: `app/src/main/assets/podcast-routine.txt` (the app has a copy button for it).
- Script format: the same JSON as Voice Studio. Pasted scripts may also use `Emma:` / `George:` or `A:` / `B:` lines.
- The Google key and routine token are encrypted with an Android Keystore key and left out of backups.
