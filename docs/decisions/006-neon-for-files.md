# 6. Files live in Neon Object Storage

30 December 2026. Accepted. Replaces Cloudflare R2, which asked for a card.

Neon needs no card, keeps the 10 MB file limit, offers read-only keys and speaks the same S3 language, so little code changed. Netlify Blobs would have cut files to 4 MB and used shared credits.

The costs:

- **No dependable lock.** Neon says its object lock is only partly enforced. A replaced pack is detected by its fingerprint and signature, not prevented, and MongoDB keeps the original
- **Keys cover a whole project.** Packs go in a second Neon project in slice 7, away from raw evidence
- Each project also has a Postgres database, which this app does not use. It sleeps when idle
