# 5. Production follows a release branch

29 December 2026. Accepted.

Each Netlify production deploy costs 15 of 300 monthly credits, shared with another project. Finished work is merged to `main` without deploying. Moving `release` up to `main` deploys Netlify and Render together, after checks pass. Pull requests use free previews.

The cost: `main` can be ahead of the live site, so the runbook must say how to compare them.
