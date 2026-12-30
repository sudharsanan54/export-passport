# Runbook

Nothing is deployed yet. The steps below are written from the hosts' documentation and are **not proven** until the first release. Correct them as you go.

## What exists

| Service | State on 30 December 2026 |
| --- | --- |
| Neon project `export-passport`, Singapore | Created, with a private `evidence` bucket |
| MongoDB Atlas | AI client access is on, read-only. No cluster yet |
| Render, Netlify | Nothing yet |

## Secrets

Enter them only in the host's own settings page. Never put them in chat, in this repository or in a `NUXT_PUBLIC_` setting, which visitors can read. `.env.example` explains each one.

## First deployment

1. **Atlas:** create a free cluster in Singapore, if offered. Add a custom role with exactly the actions in `API_ACTIONS` in `api/app/database.py`, then two users: one with that role, and an owner with `readWrite` and `dbAdmin` on `export_passport` only. Render's free plan has no fixed address, so network access must allow any address; the passwords are the protection, so make them long and random.
2. **Neon:** open the project, then **Connect**, the **Storage** tab, **Parameters only**. The four `AWS_` values there go into Render with the same names.
3. **Netlify:** create the project from this repository with `release` as its production branch. Copy its Project ID.
4. **Render:** create a Blueprint from this repository. Enter the values it asks for. Use a new random value of at least 32 characters for `NETLIFY_SIGNING_SECRET`.
5. **Netlify:** add the same value as `API_SIGNING_SECRET`, marked as secret.
6. Read the API's real address on Render. Open its `/healthz`. Then add this to `netlify.toml` and release:

   ```toml
   [[redirects]]
     from = "/api/*"
     to = "https://THE-REAL-ADDRESS/api/:splat"
     status = 200
     force = true
     signed = "API_SIGNING_SECRET"
   ```

7. Run the browser journey against the live site: in `web/`, `SITE_URL=https://the-address npm run e2e -- --trace off`. Run it once after the API has been quiet for 15 minutes.

## Deploy

Merging to `main` deploys nothing. To release, move `release` up to `main`:

```sh
git fetch origin && git log --oneline origin/release..origin/main   # what would go live
git push origin origin/main:release
```

Each release costs 15 of 300 monthly Netlify credits, shared with another project.

## Something is wrong

| Sign | Look at |
| --- | --- |
| Page stays on "waking up" | Render, `export-passport-api`, Logs |
| `/api/v1/status` is 403 through the site | The two signing secrets differ, or `NETLIFY_SITE_ID` is wrong |
| `/api/v1/status` is 503 | Atlas cluster state, or the log line about preparing the database |
| `storage` is `unavailable` | Neon key, bucket name, region or endpoint. The answer is remembered for 10 minutes |
| API won't start | Log line naming a missing setting |

Errors show a trace number. Search Render's logs for it.

## Still to write

Roll back, restore data and change keys: added and tried during the first release.
