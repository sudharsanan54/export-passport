# Runbook

Nothing is deployed yet. Slice 1 adds the real addresses and the steps to deploy, roll back, restore and change keys.

## Switch on before slice 1 can finish

| Service | Who | What | Checked 29 December 2026 |
| --- | --- | --- | --- |
| MongoDB Atlas | Owner | Organization settings: enable AI client access | Off |
| Cloudflare R2 | Owner | Dashboard, R2: enable. **Stop if it asks for a card** | Off |

## Secrets

Enter them only in the host's own settings page. Never put them in chat, in this repository or in a `NUXT_PUBLIC_` setting, which visitors can read.
