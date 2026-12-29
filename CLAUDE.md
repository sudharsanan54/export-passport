# Export Passport

Small Indian exporters collect supplier, shipment and carbon data once, then share one trusted pack with overseas buyers. Read `docs/design.md` before changing behaviour: its business rules, roles and security table are the source of truth. Work follows `docs/plans/`, one slice at a time.

## Commands

- API and database: `docker compose -f api/compose.yaml up --build`
- API checks, in `api/`: `uv run pytest` (starts its own MongoDB in Docker), `uv run ruff check .`, `uv run ruff format .`, `uv run mypy`. One test: `uv run pytest -k name`
- Web, in `web/`: `npm run dev`, `npm test`, `npm run lint`, `npm run types`
- Browser journey, in `web/`: `NITRO_PRESET=node-server npm run build`, then `npm run e2e -- --trace off` with the API running. `CHROMIUM_PATH` picks an installed browser
- Journey against the live site: `SITE_URL=https://... npm run e2e -- --trace off`

## Rules

- Every figure shows its source type: own meter, verified supplier data, unverified supplier data or official default. Never show an estimate as verified.
- Emissions use `Decimal` in Python and `Decimal128` in MongoDB. Never `float`. Round only for display.
- Unverified supplier data never replaces the official default.
- Every database query goes through the one layer that requires a company or request identity.
- Published packs are only added, never changed or deleted. Don't give the API's database user more rights to get past an error.
- Supplier and pack links are stored and logged only as hashes. Never log figures, names, emails or links.
- Errors are Problem Details. Never return or log exception text.
- The API answers only requests signed by Netlify, except `/healthz`, which must not touch the database.
- When collections, validators or indexes change, raise `SCHEMA_VERSION`. When `API_ACTIONS` changes, the role in Atlas must be changed by hand too.
- Legal rates and emission factors live in dated tables with their source. Check them against the official text; never fill one in from memory.
- Door colours identify shipments, not status. A missing mark always says what is missing in words.
- Interface text: plain English, sentence case, says what to do next. Invented data only.
- This repository is public. No secrets, account identifiers or personal details, including in plans and commit messages.
- Free plans only. Ask the owner before anything that costs money.

## Traps

- The content policy is a tag inside each page, with a hash for every inline script. Inline styles and `style=` are blocked: use classes in `main.css`.
- `web/e2e/gateway.mjs` stands in for Netlify. Its secret and site ID must match `api/compose.yaml`.
- Package updates wait 7 days (`exclude-newer` for Python). For npm, add `--before=$(date -d '7 days ago' +%F)`. A security fix may skip the wait.
- `overrides` in `web/package.json` replace vulnerable build-time packages. Remove each when Nuxt no longer needs it.

## Hosting limits

- Netlify: 15 of 300 monthly credits per production deploy, shared with another project. Production follows the `release` branch, not `main`. See `docs/decisions/005-release-branch.md`.
- Render: 750 free hours a month, shared by all the owner's projects. Never ping the API to keep it awake.
- Render may add an ending to a service's address. Check the real address before forwarding to it.
