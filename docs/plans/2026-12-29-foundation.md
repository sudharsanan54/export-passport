# Foundation (slice 1) plan

**Goal:** an almost empty Export Passport site live on Netlify, talking to its own API on Render, database and file storage, with cookies and wake-up proven and automatic checks on every push.

**Spec:** [`docs/design.md`](../design.md), sections 7 to 10.

## Constraints

- API addresses start with `/api/v1`. Errors use Problem Details with a trace number and never show internals
- Cookies are `__Host-`, `HttpOnly`, `Secure` and `SameSite=Lax`. `Strict` would drop the cookie on the return from Google sign-in
- No secrets in the repository. Free plans only. Host, database and storage as close together as the free plans allow
- Colours, type and wording follow the approved preview

## What must hold when things go wrong

1. The API is asleep: the page says it is waking up, retries gently, and stops with a clear message after two minutes
2. The database is unreachable: `/healthz` still answers, and `/api/v1/status` gives 503 without showing an address
3. Someone calls the Render address directly: refused, except for `/healthz`
4. A copied or expired Netlify signature: refused
5. An unknown `/api` address: a JSON 404, never a web page
6. File storage is off or refuses: the status says so, and nothing else breaks

## Tasks

### 1. API skeleton
- `api/`: FastAPI, `uv` lock file, Dockerfile, local MongoDB in Docker
- [x] Tests: health without a database, Problem Details 404, security headers, request size limit, rate limit

### 2. Netlify signature
- The API accepts only requests signed by Netlify's forwarding, using a shared secret held by both hosts
- [x] Tests: valid, missing, wrong, expired and wrong-site signatures

### 3. Database
- One user prepares collections and rules at release. The API's user has fewer rights and cannot change or delete packs
- [x] Tests on a real MongoDB: the API user can add a pack but cannot change or delete it; status is 503 when the database is gone
- [ ] Create the same role on the free Atlas plan and try it. MongoDB says custom roles work there, with a smaller set of actions

### 4. File storage
- [x] The API writes, reads and removes a small test file, tested against a stand-in
- [ ] The same on a real private R2 bucket
- [ ] A locked test file cannot be replaced or removed before its lock ends (use a short lock)
- Moved to slice 7, where the site first needs a key: prove that it can read but not write

### 5. Web shell
- `web/`: Nuxt, home page built ahead of time, "page not found" made by the server, container door styling, server status
- [x] Tests: status shows checking, waking, ready and unavailable
- [x] Security headers appear on built pages, server-made pages and forwarded API answers, locally. Repeat on the live site. Netlify's own header settings cover only the first

### 6. Cookie proof
- `POST` and `GET /api/v1/session-check`, removed when real sign-in arrives in slice 2
- [x] The cookie survives a round trip through the local stand-in for Netlify, a return visit from another site, and an API restart
- [ ] The same through the real Netlify

### 7. Checks
- [x] Format, types, tests, build, vulnerable packages and a browser journey on desktop and phone, including accessibility

### 8. Hosting
- [ ] Render first. Read the address it really gives, then forward to it
- [ ] Netlify production follows `release`; pull requests get previews
- [ ] The same browser journey passes on the live site, including one real wake-up from sleep
- [ ] Runbook covers deploy, roll back, restore and key changes. README, SECURITY and CLAUDE match what exists

If forwarding, cookies or signatures fail on the live site, use the design's fallback: Nuxt server routes pass requests on.

## What the owner does

| Before | Action |
| --- | --- |
| Task 3 on Atlas | Enable AI client access |
| Task 4 on Cloudflare | Enable R2. Stop if it asks for a card |
| Task 8 | Give Render and Netlify access to this repository only, and enter secrets in their settings pages |
| Task 8 | Allow this workspace to reach the new site addresses, for testing |

Tasks 1, 2, 5, 6 and 7 can be built and tested locally before any of these.

## Not in this slice

Accounts, business data, email, error reporting and connections to other projects.
