import random
import json
import os
import time
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

FILE_NAME = "quests.json"
CUSTOM_FILE = "custom_quests.json"

quests_list = [
    "Aizej uz parku un nofotografē kaut ko skaistu",
    "Atrodi kaut ko sarkanu un uztaisi bildi",
    "Uzraksti jaunu ideju telefonā",
    "Apmeklē veikalu un atrodi interesantāko produktu",
    "Uztaisi smieklīgu video ārā"
]

# =====================
# LOAD FUNCTIONS
# =====================

def load_custom():
    if not os.path.exists(CUSTOM_FILE):
        return []

    quests = []
    with open(CUSTOM_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                quests.append(json.loads(line))
            except:
                continue

    return quests


def load_quests():
    if not os.path.exists(FILE_NAME):
        return []

    quests = []
    with open(FILE_NAME, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                quests.append(json.loads(line))
            except:
                continue

    return quests


# =====================
# SAVE
# =====================

def save_quest(q):
    with open(FILE_NAME, "a") as f:
        f.write(json.dumps(q) + "\n")


# =====================
# ROUTES
# =====================

@app.route("/")
def index():
    quests = load_quests()

    # only active quests
    quests = [q for q in quests if not q.get("done", False)]

    return render_template("index.html", quests=quests)


@app.route("/new", methods=["POST"])
def new():
    all_q = quests_list + load_custom()
    all_q = [q["quest"] if isinstance(q, dict) else q for q in all_q]

    q = random.choice(all_q)

    save_quest({
    "id": str(time.time()) + str(random.randint(1,9999)),
    "quest": q,
    "done": False,
    "proof": "",
    "created_at": time.time()
})

    return redirect("/")


@app.route("/add", methods=["POST"])
def add():
    quest = request.form.get("quest", "").strip()

    if not quest:
        return redirect("/")

    with open(CUSTOM_FILE, "a") as f:
        f.write(json.dumps({"quest": quest}) + "\n")

    return redirect("/")


def format_duration(seconds):
    seconds = int(seconds)

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    if hours > 0:
        return f"{hours}h {minutes}min"
    else:
        return f"{minutes}min"


@app.route("/view")
def view():
    quests = load_quests()

    for q in quests:
        if q.get("done") and q.get("completed_at") and q.get("created_at"):
            duration = q["completed_at"] - q["created_at"]
            q["duration"] = format_duration(duration)
        else:
            q["duration"] = None

    return render_template("view.html", quests=quests)


@app.route("/complete/<quest_id>")
def complete(quest_id):
    quests = load_quests()

    for q in quests:
        if str(q.get("id")) == str(quest_id):
            if not q.get("done"):
                q["done"] = True
                q["completed_at"] = time.time()
            break

    with open(FILE_NAME, "w") as f:
        for q in quests:
            f.write(json.dumps(q) + "\n")

    return redirect("/")

# =====================
# RUN
# =====================

if __name__ == "__main__":
    app.run(debug=True)