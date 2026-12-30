# 3. A copy of each share's status sits beside the packs

29 December 2026. Accepted.

Expiry and revocation were first planned only in MongoDB, which is reached through the API. A pack could then not open while the API slept. The API now also writes a small status file to file storage, and the site reads it on every visit. If it cannot be read, the pack stays closed.

The cost: two records can disagree. Revoking therefore counts as done only when both are updated.
