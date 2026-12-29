# 1. Two hosts, one address

29 December 2026. Accepted.

Nuxt runs on Netlify and FastAPI on Render. Netlify forwards `/api/*`, so sign-in cookies belong to one address. Python suits the calculations. The cost: two hosts to run, a server that sleeps, and a forwarding limit of about 26 seconds, so the site checks that the API is awake before sending real work.
