# The Real Number Studio

This repo produces and posts one Reel a day for The Real Number (Instagram @the_real.number, YouTube @Thereal.number).
For the daily run, follow `ROUTINE.md` step by step. Never post directly: queue it, and GitHub Actions posts at `post_at`.
Hard rules: every number verified from a source fetched the same day and run in Python; no investment advice;
no em dashes; Instagram caption ends with exactly 5 hashtags including #therealnumber; voice is Kokoro am_michael.
If Samrit replies "skip", create `queue/<id>/SKIP`, commit and push.
- Storage rule (Samrit): once a Reel is live on both Instagram and YouTube, its video and cover are deleted from our storage
  (media branch and local copies). The post workflow does this itself; every run also starts with `python poster/media_branch.py clean`.
  Never delete anything from Instagram or YouTube, never delete a queued Reel, and keep briefs, specs and posted/ links.
