# Second Draft

Second Draft is a working prototype for Wysa’s **Problem 1, Coaching without a conversation**. It gives two people separate coach and learner workspaces for the same asynchronous practice round.

## Run it

Use Python 3.10 or newer. The app has zero third-party dependencies.

```sh
python3 app.py
```

Open **http://127.0.0.1:8000**. Select **Test an assumption**, create a round, and open the learner link in a second browser window. Bookmark the coach page. The two workspaces share state in a local SQLite database and refresh on demand. To run it on a trusted network or behind an HTTPS reverse proxy, set `BIND`, `PORT`, and `PUBLIC_ORIGIN` to the appropriate interface, port, and externally reachable origin. Keep practice links private.

Try a first answer such as “Roll out on Monday because most testers finished.” After saving, try a revision such as “Pilot with new customers first. I’m assuming our testers represent people setting up without help. If fewer than 8 out of 10 pilot customers finish independently, I’d hold the rollout.” Return to the coach workspace, refresh, and score both answers using the displayed rubric. Refresh the learner workspace to see the result.

Run the workflow check with `python3 -m unittest`.

## Submission write-up

**What I built.** A coach chooses a skill to practice, previews the exercise, and shares a learner link. The learner records an initial decision and reasoning. The app then reveals a targeted exercise and asks for a revision. The coach sees both answers together and scores each with the same anchored 0–2 rubric. The learner sees the results when the coach publishes them.

**Key decisions.** I used fixed scenario, prompt, and rubric packs. The coach chooses the skill, and the app delivers the corresponding exercise unchanged. For an early prototype this makes the coach’s choice easy to preview and audit, while keeping direct messages and free-text feedback out of the loop. Locking the first answer before the prompt appears gives the coach a baseline. Showing both answers makes the assessment traceable to what the learner actually wrote.

**Assumptions.** This prototype is for low-stakes practice using fictional scenarios. The coach and learner can exchange a link through an existing invitation channel. Each role link grants access to its workspace, so the two links should be kept private. Each round has one coach and one learner. An immediate score change measures performance on that exercise and can reflect familiarity with the prompt.

**Next.** I’d give learners a fresh scenario a week later with no exercise prompt. A second reviewer would score anonymized answers in randomized order with the same rubric. That would help separate transfer from prompt-following and show where reviewers disagree. I’d also add expiring invites and account-based access before using real workplace material.
