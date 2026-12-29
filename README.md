# Export Passport

Export Passport helps small Indian exporters collect supplier, shipment and carbon data once, then share one trusted pack with overseas buyers.

**Status:** designed, not built yet. There is no live site. Read the [design](docs/design.md) and the [plan for the first slice](docs/plans/2026-12-29-foundation.md).

**Try the design:** download [`preview/export-passport-preview.html`](preview/export-passport-preview.html) and open it in a browser. Its companies, emission factors and default values are invented.

## What it will do

- Show what is still missing before a shipment leaves
- Ask a supplier for data through a private link, with no account needed
- Trace every emissions figure to its source
- Publish a sealed pack that a buyer can open and check

It prepares and records data. It does not certify anything or give legal advice.

## How it will fit together

```text
Browser -> Netlify (Nuxt) -> /api forwarded -> Render (FastAPI) -> MongoDB Atlas
                          -> /p buyer packs  -> Cloudflare R2
```

| Folder | What it holds |
| --- | --- |
| `docs/` | Design, decisions, runbook and plans |
| `preview/` | The approved design preview. `source.html` is the readable version, before fonts and seals are added |
| `.claude/skills/` | Skills Claude uses here, with [sources and licences](.claude/skills/THIRD_PARTY.md) |

## Checks

GitHub scans every push to `main` or `release`, and every pull request, for secrets and unsafe code. Tests join as the code arrives.
