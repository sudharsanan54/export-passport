# Security

Report a problem privately through GitHub: **Security**, then **Report a vulnerability**. If that isn't available, contact the repository owner. Please don't open a public issue.

The threat list and planned protections are in [section 8 of the design](docs/design.md#8-security).

## In place now

- The API refuses requests that Netlify did not sign, and will not start without the signing secret
- The API's database user can add a buyer pack but cannot change or delete one. The owner's address is removed before the API starts
- The session cookie is `__Host-`, `HttpOnly`, `Secure` and `SameSite=Lax`. The database holds only its hash
- Strict content policy, security headers, request size limit and rate limit
- Errors and logs leave out exception text and rejected input
- Secret, code and package scans on every pull request; GitHub actions pinned to exact versions

## Known gaps

- Nothing is live, so these are proven only by local and automated tests.
- A copied Netlify signature works until it expires, and does not cover the request's content. Sign-in protects each action from slice 2.
- Render's free plan has no fixed address, so the database must accept connections from anywhere. Its passwords are the protection.
- If Netlify does not pass on the visitor's address, the rate limit treats everyone as one visitor. To check on the live site.
- File storage has no dependable lock, and a storage key opens its whole Neon project. Section 7 of the design explains how changes to a published pack are detected and undone.
- There are no accounts yet. Protection against forged requests arrives with them in slice 2.
