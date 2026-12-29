# Export Passport

Small Indian exporters collect supplier, shipment and carbon data once, then share one trusted pack with overseas buyers. Read `docs/design.md` before changing behaviour: its business rules, roles and security table are the source of truth. Work follows `docs/plans/`, one slice at a time.

## State

No application code yet. Slice 1 creates `web/` (Nuxt) and `api/` (FastAPI). Add their commands here when they exist.

## Rules

- Every figure shows its source type: own meter, verified supplier data, unverified supplier data or official default. Never show an estimate as verified.
- Emissions use `Decimal` in Python and `Decimal128` in MongoDB. Never `float`. Round only for display.
- Unverified supplier data never replaces the official default.
- Every database query goes through the one layer that requires a company or request identity.
- Published packs are only added, never changed or deleted. Don't give the API's database user more rights to get past an error.
- Supplier and pack links are stored and logged only as hashes. Never log figures, names, emails or links.
- Errors are Problem Details. Never return exception text.
- Legal rates and emission factors live in dated tables with their source. Check them against the official text; never fill one in from memory.
- Door colours identify shipments, not status. A missing mark always says what is missing in words.
- Interface text: plain English, sentence case, says what to do next. Invented data only.
- This repository is public. No secrets, account identifiers or personal details, including in plans and commit messages.
- Free plans only. Ask the owner before anything that costs money.

## Hosting limits

- Netlify: 15 of 300 monthly credits per production deploy, shared with another project. Production follows the `release` branch, not `main`. See `docs/decisions/005-release-branch.md`.
- Render: 750 free hours a month, shared by all the owner's projects. Never ping the API to keep it awake.
- Render may add an ending to a service's address. Check the real address before forwarding to it.
