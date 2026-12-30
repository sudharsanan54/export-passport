# Export Passport: design

29 December 2026. Status: **approved by the owner on 29 December 2026**, with the choices in section 12.

Look and feel: open [the preview](../preview/export-passport-preview.html). Companies, emission factors and default values in it are invented. It treats any report number as verified; the real rule is in section 5. Four screens work: Shipments, Carbon trace, Supplier form, Buyer pack.

## 1. Purpose

**For:** small Indian exporters whose European buyers now ask for carbon and origin evidence, and the person who chases that paperwork.

**Job:** answer three questions. What is still missing before this shipment leaves? Where did each number come from? Can my buyer trust the pack?

**Success:** an exporter sends one supplier request, gets an answer, and shares a pack that the buyer can open without an account.

**Version 1 covers:** iron and steel goods sold to the EU, one buyer per shipment.

**Not in version 1:** other CBAM sectors, filing in the EU registry, buying certificates, customs filing, freight booking, live vessel tracking, certifying anyone's data.

**Would be a failure even if it worked:** a figure nobody can trace, an estimate shown as verified, or one supplier seeing another's data.

## 2. Look and feel

The idea is a **container door carrying shipping marks**. Exporters already stencil consignee, port, case numbers and weight onto cargo, so the screen uses the same marks to show readiness.

- **Painted or missing:** a mark is stencilled on when its evidence is in. Missing marks are dashed boxes that say what is awaited, so meaning never depends on colour
- **Door colours identify shipments,** as in a real yard. They do not signal status
- **One moment of motion:** new evidence paints its mark across the door. It is still if the device asks for reduced motion
- **Type:** Big Shoulders Stencil for marks and headings, Saira for reading and numbers. Both are open licensed
- **Language:** English first. Supplier forms then get Tamil and Hindi, because small mills fill them in. Saira does not cover those scripts, so they need a companion font

## 3. Screens

| Screen | What it does |
| --- | --- |
| **Shipments** | Container doors by sailing date, what is missing and who has it |
| **Shipment** | Timeline, goods, documents, evidence, publish |
| **Carbon trace** | Total per tonne; choose any part to see its source, factor and formula |
| **Products and sites** | Goods codes, recipes (steel used per tonne), factories, meters |
| **Suppliers** | Requests, reminders, answers, verification status |
| **Supplier form** | Short form for one material and one order, opened from a private link without an account |
| **Buyer pack** | Public page with figures, documents, versions, QR code and tamper check |
| **Shares** | Active links, expiry, times opened, revoke |
| **Team, Activity, Settings** | Roles, change history, export and deletion |
| **Public** | Home, carbon border guides by product, privacy, terms |

Charts: emissions by product and supplier, supply chain map, missing data over time. Every chart has a table.

Every screen has loading, empty, error and "server is waking up" states.

## 4. Roles

| Action | Exporter admin | Compliance officer | Supplier | Buyer |
| --- | --- | --- | --- | --- |
| See shipments | All | All | No | Shared packs only |
| Add shipments, products, sites | Yes | Yes | No | No |
| Send supplier requests | Yes | Yes | No | No |
| Answer a request, add evidence | Yes, marked "entered by exporter" | Yes, same mark | The one request their link opens | No |
| Accept or return an answer | Yes | Yes | No | No |
| Publish a pack | Yes | Yes | No | No |
| Create or revoke a share link | Yes | Yes | No | No |
| See the activity history | Yes | Yes | No | No |
| Manage team, settings, deletion | Yes | No | No | No |

One person can hold different roles in different companies.

**Suppliers have no account.** Small mills may not use Google, so each request has its own private link. Anyone holding the link could answer, so every answer is marked "received by link" and counts only after the exporter accepts it.

A buyer needs only the link; signing in is optional and lets them see all packs shared with their address.

## 5. Business rules

**Every number has a source.** A figure is one of: own meter, verified supplier data, unverified supplier data, or official default. The type is always shown.

**Calculation for each tonne of product**

```text
steel used per tonne x steel emissions per tonne
+ fuel burned at the factory x fuel factor / tonnes made
= direct emissions per tonne
```

- Uses exact decimals, rounded only for display
- Electricity is recorded and shown, but not added for steel goods (see the legal table)
- Factors and defaults live in dated, versioned tables with their source. A result remembers which version it used
- The mark-up follows the **import year**, not the sailing year. A shipment near new year shows a warning
- Unverified supplier data is stored but never replaces the default. This is a **cautious reading of the rules** and needs an expert check

**Supplier requests**
- One request covers one material on one order. Three reminders at most, then it returns to the exporter
- Its link expires after 30 days, stops taking changes once the answer is accepted, and can be cancelled or replaced at any time
- An accepted answer is locked. A correction is a new answer linked to the old one
- Suppliers can withdraw consent for future use, from their link while it works and through the exporter after that. Packs already published keep the figure, and the form says so before they send

**Publishing**
- Allowed with marks missing, but the pack states each gap plainly
- "Verified" needs a report number, verifier name, date and attached report. We record it and do not check the accreditation in version 1
- A published pack cannot be edited. A correction becomes the next version, and the old one says "replaced"

**Shipment states:** draft, gathering, ready, published, shipped, arrived, cancelled.

### Legal facts behind these rules

"Confirmed" means an official EU source. Only search summaries of these pages were read, not the full legal text, so the wording must be checked before slice 6.

| Rule | Status |
| --- | --- |
| Certificate sales start 1 February 2027. The first yearly declaration, for 2026 imports, is due by 30 September 2027 ([Commission Q&A](https://link.europa.eu/4CdngF)) | Confirmed |
| Importers under 50 tonnes a year in total are exempt; above it, the whole year counts ([Regulation 2025/2083](https://eur-lex.europa.eu/eli/reg/2025/2083/oj/eng)) | Confirmed. The limit is **per importer**, so a small exporter cannot assume it applies |
| Verifiers must visit each production site for 2026 ([Luxembourg authority](https://environnement.public.lu/fr/emweltprozeduren/Autorisations/cbam-en/verification-of-emission.html)) | Confirmed by a national authority; later-year rules to confirm |
| Steel default mark-up: 10% for 2026 imports, 20% for 2027, 30% from 2028 ([GreenSutra](https://greensutra.in/?p=237208)) | To confirm in Regulation 2025/2621 |
| Actual data for bought steel needs a verified report from its producer ([CBAM Guide](https://cbamguide.com/exporters/data-requirements/)) | To confirm |
| Electricity is not charged for steel goods | To confirm in Annex II of Regulation 2023/956; sources were indirect |
| India's default for bolts (goods code 7318) | **Not found.** Must come from the official table |
| About 180 more steel and aluminium products from 2028 ([Mayer Brown](https://www.mayerbrown.com/en/insights/publications/2025/12/european-commission-issues-cbam-operational-rules-and-proposes-downstream-extension-of-the-cbam-scope)) | A proposal. No final adoption found |

**What buyers ask for:** goods code, tonnes, production site, direct emissions, bought-in steel data, verification report, any carbon price already paid. The [European fastener distributors' supplier guide](https://media.bossard.com/bg-bg/-/media/bossard-group/website/documents/supplier/cbam/efda-guide-for-non-eu-suppliers-of-fasteners-subject-to-cbam.pdf?la=bg) is the model for our forms.

## 6. Approaches

| | A. One FastAPI app, sealed packs stored as files | B. Everything inside Nuxt | C. A blockchain or shared ledger |
| --- | --- | --- | --- |
| **For** | Python suits the calculations. Packs open even while the API sleeps | One host, no sleeping server | Strong tamper story |
| **Against** | Two hosts to run | Loses the Python part of the plan; uses Netlify credits quickly | Cost and complexity for no gain here |

**Chosen: A.** Fingerprints and signatures give the tamper evidence without a ledger.

## 7. How it is built

```text
Browser
  |
Netlify: Nuxt 4.7 (public pages pre-built)
  |-- /api/*  forwarded to Render, so the browser sees one address
  |-- /p/*    buyer pack, read from file storage, works while the API sleeps
  |
Render (Docker): FastAPI 0.170, Pydantic 2, Beanie 2.4
  |-- MongoDB Atlas free cluster: data
  |-- Neon Object Storage: evidence files and sealed packs
  |-- Sentry, Resend
  '-- signed messages: Dues, TrustDesk
```

Beanie 2 uses PyMongo's own async client (4.20), so the older Motor library is not needed. Versions were read from npm and PyPI on 29 December 2026.

### One address for sign-in cookies

- Netlify forwards `/api/*` to Render. Cookies are set for the Netlify address only, so browsers treat them as first-party
- Google returns people to `/api/auth/callback` on the Netlify address. Sessions live in MongoDB; the browser holds only a random, HTTP-only cookie
- The API rejects requests that do not carry Netlify's signature, so nobody can go around the site
- Netlify's forwarding stops after about **26 seconds**, but Render can take a minute to wake. The site therefore sends short "are you awake?" checks and shows progress before sending real work, and only safe requests retry by themselves
- Proven in slice 1. Fallback: Nuxt server routes pass requests on instead

### Where files live

MongoDB's free 512 MB holds data only. Files go to **Neon Object Storage**, whose free plan includes 5 GB of files and 5 GB of downloads a month for each project, with no card. Cloudflare R2 was the first choice, but it asks for a card: see [decision 6](decisions/006-neon-for-files.md).

- The API issues a five-minute upload ticket, and the browser sends the file straight to storage. Nothing large passes through Netlify or Render
- PDF, JPG or PNG, up to 10 MB each and 200 MB per company. The API checks the real file type and fingerprint before accepting it
- Files are private and opened through short-lived links
- A storage key opens everything in its Neon project. Sealed packs and share records therefore get a second Neon project, so the site's read-only key can never open raw evidence

### How a published pack stays unchangeable

1. Publishing copies every figure, source and file fingerprint into one snapshot in a fixed format
2. The snapshot gets a SHA-256 fingerprint, includes the previous version's fingerprint, and is signed with a private key held only by the API
3. It is saved to storage under a name that contains the fingerprint. The same snapshot is kept in MongoDB, so a lost or changed file can be put back
4. The API's database account can add packs but has no permission to change or delete them
5. The buyer's browser recalculates the fingerprint and checks the signature. The preview shows the fingerprint part, including a tampered example

**Expiry and revocation** live outside the snapshot, in a separate share record. MongoDB holds the main record, and the API writes a small copy (pack, expiry, revoked or not) to file storage so packs open while the API sleeps.

- The copy is named after a hash of the link, never the link itself
- The site reads it on every visit without caching, using a key that can only read. If it cannot be read, the pack stays closed
- Revoking is reported as done only after both records are updated; a failed write is retried and shown to the exporter
- Storage does not lock files. Someone with the API's storage key could remove or replace one. The buyer's browser would show the change, and MongoDB holds the original
- Revoking stops future access; it cannot recall a file already downloaded

### Main collections

| Collection | Notes |
| --- | --- |
| `companies`, `users`, `memberships`, `sessions` | Sessions expire automatically |
| `sites`, `products`, `recipes`, `meter_readings` | Recipes are versioned |
| `suppliers`, `requests`, `answers` | Answers are only added |
| `shipments` | Holds its marks and timeline |
| `evidence` | File details and fingerprint, not the file |
| `factor_tables` | Dated, with source |
| `packs`, `shares`, `share_opens` | Packs are only added; opens store no address or name |
| `jobs`, `outbox`, `inbox`, `activity` | Safe retries, duplicate protection, history |

MongoDB has no row-level security. Every query goes through one layer that requires a company or request identity, and an automated check fails the build if code bypasses it. Database rules validate document shape as a second guard.

### API conventions

Same as Dues: `/api/v1`, pages for long lists, one Problem Details error format, request keys for publishing and submitting, and rejection of out-of-date edits.

### Connections

| With | Message | When |
| --- | --- | --- |
| Dues | Order shipped: customer, amount, terms. Sent once per shipment | When the state becomes shipped |
| TrustDesk | Supplier consent given or withdrawn; ask for a supplier's security status | Turned on in project 4 |

Each message is signed, expires, and is saved before sending. The project works fully without either.

## 8. Security

| Threat | Protection |
| --- | --- |
| One supplier or company reading another's data | Single query layer, plus a test for every role on every endpoint |
| Guessed or leaked pack links | Long random links, expiry, revoke, rate limits, kept out of search engines |
| Guessed or leaked supplier links | Long random links stored only as a hash, one request each, 30-day expiry, rate limits, no address passed to other sites, and the exporter accepts every answer |
| Harmful uploads | Type and size checks, random names, always downloaded, never run or displayed on our address |
| Changed figures after publishing | Section 7: fingerprint, signature, and an original in MongoDB that the API cannot edit |
| False claims of verification | Report required, source type always shown, "recorded, not certified" wording |
| Injected database queries | Typed input only; objects from users never become query operators |
| Forged requests | Same-site cookies, anti-forgery token, Google sign-in with state and one-time code checks |
| Signing key leak | Key stored only at the host; packs name their key so it can be replaced |
| Trade secrets in logs | Figures, names and emails removed before logging |

Account deletion removes personal data after 30 days. Published packs contain company names, not people. The public demo resets daily and sends no email.

## 9. Quality

- **Calculations:** worked examples checked by hand, plus random cases proving that parts always add up to the total
- **Sealing:** tests change one character and expect the check to fail; the browser and API must produce the same fingerprint
- **Database:** tests run against a real MongoDB, including two people publishing at once
- **Journeys:** request, supplier answer, publish, buyer check and revoke, on desktop and phone
- **Accessibility:** WCAG 2.2 AA checks, and a screen reader hears "missing" for every unpainted mark
- **Speed and search:** main content within 2.5 seconds on a mid-range phone; public guides pre-built with structured data

**Every pull request:** format, types, build, tests, access tests, dependency, secret and code scans, free preview. **Release:** in batches, because each production deploy costs 15 of the 300 monthly Netlify credits, shared with ClaimReady.

## 10. Build order

| Slice | Result you can see |
| --- | --- |
| 1. Foundation | Site and API live, forwarding, cookie and wake-up proven, database and storage connected |
| 2. Accounts | Google sign-in, companies, team, roles |
| 3. Shipments | Products, sites, shipments, the container yard |
| 4. Evidence | Uploads, documents, marks being painted |
| 5. Suppliers | Requests, supplier form, reminders |
| 6. Carbon trace | Factor tables, calculation, sources, charts |
| 7. Buyer pack | Publish, seal, QR code, versions, revoke |
| 8. Public pages | Home, guides, search setup, supplier form languages |
| 9. Connections | Shipped orders to Dues; TrustDesk ready but off |
| 10. Review and launch | Code review, security review, fixes, monitoring, README |

## 11. Known limits

- The API sleeps after 15 quiet minutes. Buyer packs and public pages still open
- Without a domain, supplier requests are copied as a link and sent by the exporter, because email reaches only the owner
- Google sign-in shows only basic profile access, but its app setup needs the owner's Google account
- A supplier link does not prove who typed the answer

## 12. Choices the owner approved

1. The container door look and the name "Export Passport"
2. Steel goods to the EU only in version 1
3. Unverified supplier data never replaces the default, until an expert confirms the rule
4. Buyers need no account, and links last six months unless revoked
5. Packs may be published with gaps, as long as each gap is shown
6. Neon Object Storage for files, which adds a third host. Chosen on 30 December 2026, because Cloudflare R2 asked for a card
7. Suppliers answer through a private link, without Google sign-in
8. A public repository
