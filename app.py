"""Second Draft, a standard-library prototype."""
import json
import os
import re
import secrets
import sqlite3
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PACKS = {
    "assumptions": {
        "title": "Test an assumption",
        "scenario": "A new onboarding flow helped 8 of 10 testers finish setup. Your team wants to roll it out to every customer on Monday. What would you do, and why?",
        "prompt": "Name the assumption your recommendation depends on. What small test could disprove it? Say what result would change your decision.",
        "rubric": ["No decision-critical assumption is named.", "Names a decision-critical assumption, with no actionable test and decision threshold.", "Names a decision-critical assumption, an actionable test, and the result that would change the decision."],
    },
    "alternatives": {
        "title": "Compare real alternatives",
        "scenario": "Support tickets about billing have doubled. You have one sprint to respond. The team proposes rewriting the billing FAQ. What would you do, and why?",
        "prompt": "Describe another realistic option. Compare it with the FAQ rewrite using the same criterion, then explain when you would pick each option.",
        "rubric": ["Considers one option only.", "Names a realistic alternative, with no comparison using a shared criterion.", "Compares realistic options on the same criterion and explains when each is preferable."],
    },
}


def advance(case, role, action, fields):
    answer = fields.get("answer", "").strip()
    if role == "learner" and 0 < len(answer) <= 3000:
        if action == "baseline" and case["baseline"] is None:
            return {"baseline": answer}
        if action == "revise" and case["baseline"] is not None and case["revision"] is None:
            return {"revision": answer}
    if role == "coach" and action == "rate" and case["revision"] and case["scores"] is None:
        scores = [fields.get("before"), fields.get("after")]
        if all(score in ("0", "1", "2") for score in scores):
            return {"scores": [int(score) for score in scores]}
    raise ValueError("This step is unavailable, or the response is incomplete. Check the current round below.")


def view(case, role):
    pack = PACKS[case["pack"]]
    visible = dict(case)
    visible.update(title=pack["title"], scenario=pack["scenario"])
    if role == "coach" or case["baseline"] is not None:
        visible["prompt"] = pack["prompt"]
        visible["rubric"] = pack["rubric"]
    return visible


def page(content, title="Second Draft"):
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | Second Draft</title><link rel="stylesheet" href="/style.css">
<header><a href="/">Second Draft</a><span>Coaching practice</span></header>
<main>{content}</main></html>"""


def home():
    options = "".join(
        f'<label class="option"><input type="radio" name="pack" value="{key}" required>'
        f'<span><strong>{pack["title"]}</strong><small>{pack["scenario"]}</small></span></label>'
        for key, pack in PACKS.items()
    )
    return page(f"""<div class="intro"><h1>Give someone a reason to rethink.</h1>
<p>Choose a skill and share a practice link. Your learner records a first answer, works through a guided exercise, and revises. You review both answers when they finish.</p></div>
<section><h2>Start a coaching round</h2><form method="post" action="/create">
<fieldset><legend>Choose a reasoning skill</legend>{options}</fieldset>
<button>Create round</button></form></section>""")


def response_form(action, label, button):
    return f"""<form method="post"><input type="hidden" name="action" value="{action}">
<label for="answer">{label}</label><textarea id="answer" name="answer" required maxlength="3000" rows="5"></textarea>
<button>{button}</button></form>"""


def round_page(case, role, learner, error=""):
    data = view(case, role)
    before, after, scores = data["baseline"], data["revision"], data["scores"]
    stage = 3 if scores else 2 if after is not None else 1 if before is not None else 0
    steps = "".join(
        f'<li{" aria-current=step" if i == stage else ""}>{label}</li>'
        for i, label in enumerate(("First answer", "Revision", "Review", "Complete"))
    )
    content = f"""<p class="role">{role.capitalize()} workspace</p><h1>{data["title"]}</h1>
<ol class="steps">{steps}</ol><section class="scenario"><h2>Scenario</h2><p>{data["scenario"]}</p></section>"""
    if error:
        content += f'<p class="error" role="alert">{escape(error)}</p>'
    if role == "coach":
        content += f"""<section><h2>Share the practice link</h2>
<p>Keep this coach page bookmarked. Send only the learner link below.</p>
<label for="share">Learner link</label><input id="share" readonly value="{escape(learner, quote=True)}" onfocus="this.select()">
<p><a href="{escape(learner, quote=True)}">Open learner workspace</a></p>
<details><summary>Preview the exercise</summary><p>{data["prompt"]}</p></details></section>"""
    if role == "learner" and before is None:
        content += '<section><h2>Write your first answer</h2><p>Commit your current reasoning to unlock the exercise.</p>'
        content += response_form("baseline", "Your first answer", "Save and reveal exercise") + "</section>"
    if role == "learner" and before is not None and after is None:
        content += f'<section><h2>Revisit your reasoning</h2><p>{data["prompt"]}</p><details><summary>Your first answer</summary><p class="answer">{escape(before)}</p></details>'
        content += response_form("revise", "Your revised answer", "Save revision") + "</section>"
    if after is None and role == "coach":
        status = "Waiting for the learner’s first answer." if before is None else "The learner has saved a first answer. Their revision is pending."
        content += f'<section><h2>Round status</h2><p>{status}</p><a href="">Refresh status</a></section>'
    if after is not None:
        content += f"""<section><h2>Compare answers</h2><div class="compare">
<article><h3>First answer</h3><p class="answer">{escape(before)}</p></article>
<article><h3>Revision</h3><p class="answer">{escape(after)}</p></article></div></section>"""
        if scores is not None:
            delta = scores[1] - scores[0]
            content += f'<section><h2>Coach assessment</h2><p class="score">{scores[0]}/2 to {scores[1]}/2 <small>({delta:+d})</small></p><p>This reflects the coach’s assessment on this exercise.</p></section>'
        elif role == "coach":
            options = "".join(f'<option value="{i}">{i}</option>' for i in range(3))
            criteria = "".join(f"<li>{item}</li>" for item in data["rubric"])
            content += f"""<section><h2>Apply the same rubric to both answers</h2>
<ol start="0">{criteria}</ol><form method="post"><input type="hidden" name="action" value="rate">
<div class="compare"><label>First answer score<select name="before" required><option value="">Choose</option>{options}</select></label>
<label>Revision score<select name="after" required><option value="">Choose</option>{options}</select></label></div>
<button>Publish assessment</button></form></section>"""
        else:
            content += '<section><h2>Review pending</h2><p>Your coach can now score both answers using the exercise rubric.</p><a href="">Refresh status</a></section>'
    return page(content, data["title"])


class Handler(BaseHTTPRequestHandler):
    def send(self, body, status=200, kind="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, path):
        self.send_response(303)
        self.send_header("Location", path)
        self.end_headers()

    def fields(self):
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 <= size <= 50000:
            raise ValueError("Response is too large.")
        fields = parse_qs(self.rfile.read(size).decode(), max_num_fields=12)
        return {key: values[0] for key, values in fields.items()}

    def route(self, post=False):
        path = urlsplit(self.path).path
        if path == "/" and not post:
            return self.send(home())
        if path == "/style.css" and not post:
            return self.send(Path(__file__).with_name("style.css").read_text(), kind="text/css; charset=utf-8")
        try:
            fields = self.fields() if post else {}
        except ValueError:
            return self.send(page('<h1>Invalid request</h1><a href="/">Return home</a>'), 400)
        with sqlite3.connect(self.server.database) as db:
            if post:
                db.execute("BEGIN IMMEDIATE")
            if post and path == "/create" and fields.get("pack") in PACKS:
                coach, learner = (secrets.token_urlsafe(24) for _ in range(2))
                case = dict(pack=fields["pack"], baseline=None, revision=None, scores=None)
                db.execute("INSERT INTO rounds VALUES (?, ?, ?)", (coach, learner, json.dumps(case)))
                db.commit()
                return self.redirect(f"/coach/{coach}")
            match = re.fullmatch(r"/(coach|learner)/([A-Za-z0-9_-]{32})", path)
            if match:
                role, token = match.groups()
                query = "SELECT coach, learner, data FROM rounds WHERE coach=?" if role == "coach" else "SELECT coach, learner, data FROM rounds WHERE learner=?"
                row = db.execute(query, (token,)).fetchone()
                if row:
                    coach, learner, raw = row
                    origin = os.environ.get("PUBLIC_ORIGIN", f"http://{self.headers.get('Host', 'localhost')}")
                    link = f"{origin.rstrip('/')}/learner/{learner}"
                    case = json.loads(raw)
                    error = ""
                    if post:
                        try:
                            case.update(advance(case, role, fields.get("action"), fields))
                            db.execute("UPDATE rounds SET data=? WHERE coach=?", (json.dumps(case), coach))
                            db.commit()
                            return self.redirect(path)
                        except ValueError as exc:
                            error = str(exc)
                    return self.send(round_page(case, role, link, error), 400 if error else 200)
        return self.send(page('<h1>Round unavailable</h1><p>Check the practice link or start a new round.</p><a href="/">Return home</a>'), 404)

    def do_GET(self):
        self.route()

    def do_POST(self):
        self.route(post=True)

    def log_request(self, code="-", size="-"):
        # URLs contain role credentials.
        pass


if __name__ == "__main__":
    database = os.environ.get("DATABASE", "rounds.sqlite3")
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS rounds (coach TEXT PRIMARY KEY, learner TEXT UNIQUE, data TEXT NOT NULL)")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((os.environ.get("BIND", "127.0.0.1"), port), Handler)
    server.database = database
    print(f"Second Draft is listening on port {port}", flush=True)
    server.serve_forever()
