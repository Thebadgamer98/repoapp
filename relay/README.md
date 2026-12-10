# Feedback relay

A tiny Cloudflare Worker that lets people send feedback from the app **without a GitHub account**.
The app POSTs the feedback here and the Worker files it as a GitHub issue (labels `feedback`, `via-app`,
plus `bug` or `enhancement`). The GitHub token lives only in the Worker as a secret, never in the APK.

The build workflow (`.github/workflows/build.yml`) deploys this Worker and bakes its URL into the APK,
but only once the three secrets below exist. Without them the app uses the GitHub-login route.

## One-time setup

1. **GitHub token for the Worker.** GitHub > Settings > Developer settings > Personal access tokens >
   Fine-grained tokens > Generate new token. Repository access: *Only select repositories* > `repoapp`.
   Permissions: *Issues: Read and write* (nothing else). Pick the longest expiry and note the date.
2. **Cloudflare account.** Sign up free at dash.cloudflare.com. Open *Workers & Pages* once so your
   `workers.dev` subdomain is created. Copy your **Account ID** (shown on the Workers & Pages overview).
3. **Cloudflare API token.** My Profile > API Tokens > Create Token > template *Edit Cloudflare Workers* >
   Account Resources: your account > Continue > Create.
4. **Repo secrets.** github.com/Thebadgamer98/repoapp > Settings > Secrets and variables > Actions >
   New repository secret, three times:
   - `FEEDBACK_ISSUES_TOKEN` = token from step 1
   - `CLOUDFLARE_API_TOKEN` = token from step 3
   - `CLOUDFLARE_ACCOUNT_ID` = Account ID from step 2
5. **Rebuild.** Actions > Build APK > Run workflow (on `main`). The run summary and the `latest` release
   notes show `Feedback relay: https://railhistory-feedback.<you>.workers.dev` when it worked.

## Protection
- At most 3 submissions per minute per IP, size limits on every field, a honeypot field.
- `@mentions` and `#123` references in user text are neutralised so nobody gets pinged.
- If spam ever gets through: delete the issues, and revoke the token in step 1 to switch the relay off.

## When the token expires
Make a new one (step 1), update `FEEDBACK_ISSUES_TOKEN`, and re-run the build. Until then, sends fail
and the app tells people to post on GitHub or share instead.

## Article requests
The same Worker also accepts `type: "article"` (topic in `summary`, notes in `description`) and files an issue
labelled `article-request`, `via-app`. No extra setup. See `docs/ARTICLE-REQUESTS.md`.
