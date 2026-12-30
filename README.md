# Export Passport

Export Passport helps small Indian exporters collect supplier, shipment and carbon data once, then share one trusted pack with overseas buyers.

**Status:** being built. The foundation runs on a computer: the site, the API and its database. There is no live site, and there are no accounts or shipments yet. Read the [design](docs/design.md) and the [plan for this slice](docs/plans/2026-12-29-foundation.md).

**Try the design:** download [`preview/export-passport-preview.html`](preview/export-passport-preview.html) and open it in a browser. Its companies, emission factors and default values are invented.

## What it will do

- Show what is still missing before a shipment leaves
- Ask a supplier for data through a private link, with no account needed
- Trace every emissions figure to its source
- Publish a sealed pack that a buyer can open and check

It prepares and records data. It does not certify anything or give legal advice.

## Run it on your computer

You need [Docker](https://www.docker.com) and [Node.js](https://nodejs.org) 22 or later. No keys or accounts are needed.

```sh
docker compose -f api/compose.yaml up --build --detach
cd web
npm ci
NITRO_PRESET=node-server npm run build
PORT=3000 node .output/server/index.mjs &
node e2e/gateway.mjs
```

Open http://localhost:4173. The last command stands in for Netlify, which joins the site and the API at one address.

## How it will fit together

```text
Browser -> Netlify (Nuxt) -> /api forwarded -> Render (FastAPI) -> MongoDB Atlas
                          -> /p buyer packs  -> Neon Object Storage
```

| Folder | What it holds |
| --- | --- |
| `api/` | FastAPI app, database rules and tests |
| `web/` | Nuxt site, unit tests and browser tests |
| `docs/` | Design, decisions, runbook and plans |
| `preview/` | The approved design preview. `source.html` is the readable version, before fonts and seals are added |
| `netlify.toml`, `render.yaml` | Hosting |
| `.claude/skills/` | Skills Claude uses here, with [sources and licences](.claude/skills/THIRD_PARTY.md) |

## Checks

GitHub scans every push to `main` or `release`, and every pull request, for secrets, unsafe code and vulnerable packages, and runs these:

| Command | Run in | What it does |
| --- | --- | --- |
| `uv run pytest` | `api/` | API tests against a real MongoDB (needs Docker and [uv](https://docs.astral.sh/uv/)) |
| `uv run ruff check .` and `uv run mypy` | `api/` | Style and types |
| `npm test`, `npm run lint`, `npm run types` | `web/` | Unit tests, style and types |
| `npm run e2e` | `web/` | Browser tests on desktop and phone sizes, with accessibility checks |
