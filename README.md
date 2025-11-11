# Motu

A minimal web app to collect **anything** you want to learn (not just languages) and review it with a simple spaced-repetition flow.

**MVP scope**
- Add an item (**atoll** = category/folder, `lemma`, optional `meaning`)
- Learn due items (reveal → grade: Again/Hard/Good/Easy)
- Single local user (no auth)
- Local **SQLite** DB persisted via a Docker volume

_Deferred for later:_ auth, search, import/export, analytics, AI features, tests, cloud deploys.

---

## Stack

- **Backend:** FastAPI + SQLite (straight SQL for MVP)
- **Frontend:** Next.js (App Router) + React
- **Runtime:** Docker & docker compose

---

## Configuration

### Backend
- `DATABASE_URL` — defaults to `sqlite:////data/motu.db`
- `ALLOWED_ORIGINS` — defaults to `http://localhost:3000`

### Frontend
- `NEXT_PUBLIC_API_BASE_URL` — defaults to `http://localhost:8000` (set in compose)

SQLite data persists in the Docker volume `motu_data`.

---

## MVP Features

### 1) Add an item
Route: **`/add`**

Fields:
- **Atoll** (free text; e.g., `yoga`, `shell`, `french`, `algorithms`)
- **Lemma** (required; the thing you’re learning)
- **Meaning** (optional; note/definition/hint)

Creates or upserts `(atoll, lemma)` and ensures it’s due **today** for the local user.

### 2) Learn flow
Route: **`/learn`**

- Shows due items
- “Reveal” the meaning
- Grade: **Again (0), Hard (2), Good (4), Easy (5)**

**Scheduling (Leitner fixed intervals)**

| Stage | Next review (days) |
|-----:|---------------------|
| 1    | 1                   |
| 2    | 2                   |
| 3    | 4                   |
| 4    | 7                   |
| 5    | 14                  |

Rules:
- `grade ≤ 2` ⇒ `stage = 1`  
- `grade ≥ 4` ⇒ `stage = min(stage + 1, 5)`

---

## API

Base URL: `http://localhost:8000`

### Health
`GET /api/health/ping`  
**Response**
```json
{ "status": "ok" }

### Create / Attach item
`POST /api/words/`
**Body**
```json
{ "atoll": "shell", "lemma": "grep -R", "meaning": "recursive search" }
**Response**
```Json
{ "id": 1, "atoll": "shell", "lemma": "grep -R", "meaning": "recursive search" }

### Get next due items
`GET /api/learn/next?limit=20`
**Response**
```Json
[
  { "id": 1, "lemma": "grep -R", "meaning": "recursive search" }
]

### Submit Review
`POST /api/review/`
**Body**
```Json
{ "word_id": 1, "grade": 4 }
**Response**
{ "ok": true }

### cURL smoke test

curl -X POST localhost:8000/api/words/ \
  -H 'Content-Type: application/json' \
  -d '{"atoll":"shell","lemma":"grep -R","meaning":"recursive search"}'

curl localhost:8000/api/learn/next

curl -X POST localhost:8000/api/review/ \
  -H 'Content-Type: application/json' \
  -d '{"word_id":1,"grade":4}'

# Quick Start

# from the repo root
docker compose up --build

# Frontend → http://localhost:3000
# Backend  → http://localhost:8000/docs

## Data Model

Tables are auto-created on backend start.

- word
- user_word
- review
