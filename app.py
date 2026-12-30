import os, re, json
from flask import Flask, request, jsonify, render_template
from pydantic import BaseModel, Field
from typing import Literal

app = Flask(__name__)

AREAS = {
    "deliverables": ("Deliverables", 25),
    "features": ("Features / scope", 20),
    "content": ("Content & responsibilities", 15),
    "timeline": ("Timeline", 15),
    "budget": ("Budget signals", 10),
    "done": ("Definition of done", 15),
}

class Item(BaseModel):
    area: Literal["deliverables","features","content","timeline","budget","done"]
    label: Literal["Confirmed","Unclear","Missing"]
    point: str
    evidence: str = ""          # verbatim quote; required for Confirmed/Unclear
    question: str = ""          # client question for Unclear/Missing
    priority: int = Field(default=3, ge=1, le=3)  # 1 = most blocking

class Extraction(BaseModel):
    items: list[Item]

PROMPT = """You review a vague client project request for a freelancer.
Extract points into areas: deliverables, features, content, timeline, budget, done.
Label each Confirmed (explicitly stated), Unclear (mentioned vaguely, e.g. modern/simple/ASAP/jaldi), or Missing (not mentioned).
Rules:
- NEVER invent requirements. Confirmed/Unclear MUST include evidence: an exact verbatim quote copied from the request.
- Cover every area at least once; use Missing when an area is absent.
- For Unclear/Missing, write one short client question and priority 1 (blocks quoting/starting), 2, or 3.
- Keep points short and factual.
- If two stated requirements conflict (e.g. "one page only" plus extra sections), add an Unclear item naming the conflict, quoting both phrases, with a priority-1 question asking which is correct.
Request:
\"\"\"{text}\"\"\""""

def normalise(s): return re.sub(r"\s+", " ", s.strip().lower())

def validate(items, original):
    """Demote any Confirmed/Unclear item whose quote is not in the original."""
    hay = normalise(original); out = []
    for it in items:
        if it.label in ("Confirmed", "Unclear"):
            if not it.evidence or normalise(it.evidence) not in hay:
                it = it.model_copy(update={"label": "Missing", "evidence": "",
                    "question": it.question or f"Could you confirm: {it.point}?"})
        out.append(it)
    return out

def score(items):
    breakdown = {}
    for key, (name, weight) in AREAS.items():
        labels = [i.label for i in items if i.area == key]
        if "Confirmed" in labels and "Unclear" not in labels: pts = weight
        elif "Confirmed" in labels or "Unclear" in labels: pts = weight // 2
        else: pts = 0
        breakdown[key] = {"name": name, "points": pts, "max": weight}
    return sum(v["points"] for v in breakdown.values()), breakdown

def extract(text):
    import time
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    models = [os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
              "gemini-3.1-flash-lite"]
    last = None
    for model in models:
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model=model, contents=PROMPT.format(text=text),
                    config={"response_mime_type": "application/json",
                            "response_schema": Extraction})
                return Extraction.model_validate_json(resp.text).items
            except Exception as e:
                last = e
                if "503" not in str(e) and "429" not in str(e):
                    raise
                time.sleep(2 * (attempt + 1))
    raise last

@app.get("/")
def home(): return render_template("index.html")

@app.post("/api/analyse")
def analyse():
    text = (request.get_json(silent=True) or {}).get("text", "").strip()
    if len(text) < 10:
        return jsonify(error="Paste the client's full request first."), 400
    try:
        items = validate(extract(text), text)
    except Exception as e:
        app.logger.exception(e)
        return jsonify(error="Analysis failed. Please try again in a moment."), 502
    total, breakdown = score(items)
    questions = sorted([i for i in items if i.label != "Confirmed" and i.question],
                       key=lambda i: i.priority)
    return jsonify(original=text, score=total, breakdown=breakdown,
                   items=[i.model_dump() for i in items],
                   questions=[{"q": i.question, "priority": i.priority} for i in questions])

@app.get("/healthz")
def health(): return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
