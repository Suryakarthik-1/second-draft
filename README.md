# Second Draft

[Open the live demo](https://second-draft-coaching.wakingrat8.chatgpt.site). No installation or sign-in is required.

I built Second Draft for Wysa’s Problem 1, Coaching without a conversation. The coach and learner use separate links to work through the same practice round on their own time.

## Run it

1. Pick **Test an assumption** and select **Create round**. Bookmark the coach page.
2. Select **Open learner workspace** to try the other role in a second tab. Save a first answer. For example, “Roll out on Monday because most testers finished.”
3. Read the exercise and save a revision. Try “Pilot with new customers first. I’m assuming our testers represent people setting up without help. If fewer than 8 out of 10 pilot customers finish independently, I’d hold the rollout.”
4. Refresh the coach tab. Score both answers using the same 0–2 rubric and select **Publish assessment**.
5. Refresh the learner tab to see the score.

### Run locally from source

The local version uses Python 3.10 or newer and has zero third-party dependencies.

```sh
python3 app.py
```

Open http://127.0.0.1:8000. The local version stores rounds in SQLite. To run it on a trusted network or behind an HTTPS reverse proxy, configure `BIND`, `PORT`, and `PUBLIC_ORIGIN` for your setup.

Run the workflow check with `python3 -m unittest`.

## Submission write-up

### What I built

The coach picks a reasoning skill, previews the exercise, and shares a learner link. The learner writes down an initial decision and their reasoning. Saving that answer unlocks a prompt for the revision. The coach reviews both answers side by side and publishes the two scores for the learner to see.

### Why I built it this way

Each skill has a fixed scenario, prompt, and rubric. The coach can preview exactly what the learner will see, and the app delivers it unchanged. There’s no chat or free-text feedback from the coach. Saving the first answer before showing the prompt gives the coach a baseline. Putting the answers side by side makes it easy to check what changed and why it earned a different score.

### Assumptions

I designed this for one coach and one learner using fictional, low-stakes scenarios. They can share the learner link through an existing invitation channel. Each role link grants access to its workspace, so keep both links private. A higher revision score shows stronger performance on that exercise and may reflect familiarity with the prompt.

### What I’d try next

A week later, I’d give the learner a fresh scenario without a prompt. A second reviewer would score anonymized answers in random order using the same rubric. That would help show whether the skill carried over and where the reviewers disagreed. I’d add expiring invitations and accounts before using real workplace material.
