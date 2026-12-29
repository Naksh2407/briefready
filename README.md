# BriefReady

Turns a vague client project request into a clear brief for freelancers:
points labelled Confirmed / Unclear / Missing with quoted evidence, a
deterministic Brief Readiness Score, a confirmed-only deliverables checklist,
and prioritised client questions. Assumptions are never presented as facts.

Built solo by Nakshatra Goyal (team nakshgoyal24) for CodeOfDuty Round 2,
29 Dec 2026 – 1 Jan 2027.

## Stack
Python, Flask, Gunicorn, Pydantic strict JSON schema, Google Gen AI SDK
(Gemini API), HTML/CSS/vanilla JS, Docker. Deployed on Render (free tier);
the Round 1 plan named Cloud Run, changed because no fresh Google Cloud
credits were available — the container is identical either way.

## How it works
1. Freelancer pastes one client request.
2. Gemini extracts points into six brief areas under a Pydantic schema;
   Confirmed/Unclear items must cite a verbatim quote.
3. Server-side validation demotes any item whose quote does not appear in
   the original request — the system cannot invent requirements.
4. Readiness Score is computed deterministically from label coverage
   (Deliverables 25, Features 20, Content 15, Timeline 15, Budget 10,
   Definition of done 15) — never by the model.
5. Checklist uses Confirmed items only; gaps are "To be confirmed".

## Run locally
```
pip install -r requirements.txt
GEMINI_API_KEY=your_key python app.py
```
Get a free key at aistudio.google.com. Never commit the key.

## Disclosure
AI assistance (Muse) was used for code drafting and documentation;
architecture, testing and submission decisions are the author's.
