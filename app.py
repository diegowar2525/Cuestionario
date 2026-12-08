import json
import os
import random
import secrets
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, send_file, session, url_for

ROOT = Path(__file__).resolve().parent
TOTAL = 20
BANK = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
QUESTIONS = {q["id"]: q for q in BANK if q["correct"]}

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("RENDER") == "true",
    MAX_CONTENT_LENGTH=8192,
)


@app.after_request
def prevent_stale_quiz(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home():
    return render_template("quiz.html", total=TOTAL, available=len(QUESTIONS))


@app.post("/iniciar")
def start():
    rounds = [
        [key, random.sample(range(len(QUESTIONS[key]["options"])), len(QUESTIONS[key]["options"]))]
        for key in random.sample(list(QUESTIONS), TOTAL)
    ]
    session["quiz"] = {"rounds": rounds, "answers": [], "token": secrets.token_urlsafe(18)}
    return redirect(url_for("quiz"), code=303)


@app.route("/cuestionario", methods=["GET", "POST"])
def quiz():
    attempt = session.get("quiz")
    if attempt is None:
        return redirect(url_for("home"), code=303)

    rounds = attempt["rounds"]
    answers = attempt["answers"]
    position = len(answers)
    showing_feedback = position > 0 and not request.args.get("siguiente")

    if request.method == "POST":
        if request.form.get("token") != attempt["token"] or request.form.get("position") != str(position):
            return redirect(url_for("quiz"), code=303)
        if position == TOTAL:
            return redirect(url_for("quiz", siguiente=1), code=303)
        _, order = rounds[position]
        selected = request.form.get("option", type=int)
        if selected not in order:
            return redirect(url_for("quiz", siguiente=1, elegir=1), code=303)
        answers.append(selected)
        session["quiz"] = attempt
        return redirect(url_for("quiz"), code=303)

    if position == TOTAL and not showing_feedback:
        results = [(QUESTIONS[key], answer) for (key, _), answer in zip(rounds, answers)]
        score = sum(answer in q["correct"] for q, answer in results)
        errors = [(q, answer) for q, answer in results if answer not in q["correct"]]
        return render_template("quiz.html", total=TOTAL, score=score, errors=errors)

    index = position - 1 if showing_feedback else position
    key, order = rounds[index]
    selected = answers[index] if showing_feedback else None
    return render_template(
        "quiz.html", q=QUESTIONS[key], order=order, token=attempt["token"],
        index=index, total=TOTAL, answered=position, selected=selected,
        feedback=showing_feedback, missing=request.args.get("elegir"),
    )


@app.get("/descargar")
def download():
    archive = os.environ.get("QUIZ_ARCHIVE")
    if not archive:
        abort(404)
    return send_file(archive, as_attachment=True, download_name="cuestionario-python.zip")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
