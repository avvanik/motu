from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from datetime import date, timedelta
import os

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./motu.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ---- schema (SQLite: keep it super simple) ----
with engine.begin() as conn:
    conn.exec_driver_sql("""
    CREATE TABLE IF NOT EXISTS word (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      collection TEXT NOT NULL,                 -- general category/folder
      lemma TEXT NOT NULL,
      meaning TEXT,
      created_at TEXT DEFAULT (datetime('now'))
    );
    """)
    conn.exec_driver_sql("CREATE UNIQUE INDEX IF NOT EXISTS uq_word_collection_lemma ON word(collection, lemma);")
    conn.exec_driver_sql("""
    CREATE TABLE IF NOT EXISTS user_word (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT NOT NULL,
      word_id INTEGER NOT NULL REFERENCES word(id) ON DELETE CASCADE,
      added_at TEXT DEFAULT (datetime('now')),
      stage INTEGER NOT NULL DEFAULT 1,
      ease_factor INTEGER NOT NULL DEFAULT 25,
      interval_days INTEGER NOT NULL DEFAULT 0,
      due_date TEXT NOT NULL DEFAULT (date('now')),
      UNIQUE(user_id, word_id)
    );
    """)
    conn.exec_driver_sql("""
    CREATE TABLE IF NOT EXISTS review (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT NOT NULL,
      word_id INTEGER NOT NULL REFERENCES word(id) ON DELETE CASCADE,
      reviewed_at TEXT DEFAULT (datetime('now')),
      grade INTEGER NOT NULL
    );
    """)

LOCAL_USER = "local-user"

app = FastAPI(title="Motu")

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in allowed_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- models (pydantic) ----
class WordCreate(BaseModel):
    collection: str
    lemma: str
    meaning: str | None = None

class WordOut(BaseModel):
    id: int
    collection: str
    lemma: str
    meaning: str | None = None

class ReviewIn(BaseModel):
    word_id: int
    grade: int = Field(ge=0, le=5)

# ---- helpers ----
STAGE_INTERVAL = {1:1, 2:2, 3:4, 4:7, 5:14}

def today_str():
    return date.today().isoformat()

# ---- routes ----
@app.get("/api/health/ping")
def ping():
    return {"status": "ok"}

@app.post("/api/words/", response_model=WordOut)
def create_word(payload: WordCreate):
    lemma = payload.lemma.strip()
    if not lemma:
        raise HTTPException(400, "lemma must not be empty")
    with engine.begin() as conn:
        row = conn.execute(
            text("SELECT id, collection, lemma, meaning FROM word WHERE collection=:c AND lemma=:w"),
            {"c": payload.collection, "w": lemma}
        ).fetchone()
        if row is None:
            conn.execute(
                text("INSERT INTO word(collection, lemma, meaning) VALUES (:c,:w,:m)"),
                {"c": payload.collection, "w": lemma, "m": payload.meaning}
            )
            row = conn.execute(
                text("SELECT id, collection, lemma, meaning FROM word WHERE collection=:c AND lemma=:w"),
                {"c": payload.collection, "w": lemma}
            ).fetchone()
        conn.execute(
            text("""INSERT OR IGNORE INTO user_word(user_id, word_id, stage, ease_factor, interval_days, due_date)
                    VALUES (:u, :wid, 1, 25, 0, :d)"""),
            {"u": LOCAL_USER, "wid": row.id, "d": today_str()}
        )
        return WordOut(id=row.id, collection=row.collection, lemma=row.lemma, meaning=row.meaning)

@app.get("/api/learn/next")
def get_next(limit: int = 20):
    with engine.begin() as conn:
        rows = conn.execute(text("""
            SELECT word.id, word.lemma, word.meaning
            FROM word
            JOIN user_word uw ON uw.word_id = word.id
            WHERE uw.user_id = :u AND uw.due_date <= :d
            LIMIT :lim
        """), {"u": LOCAL_USER, "d": today_str(), "lim": limit}).fetchall()
        return [{"id": r.id, "lemma": r.lemma, "meaning": r.meaning} for r in rows]

@app.post("/api/review/")
def review(inb: ReviewIn):
    with engine.begin() as conn:
        # record review
        conn.execute(text("""
            INSERT INTO review(user_id, word_id, grade) VALUES (:u, :wid, :g)
        """), {"u": LOCAL_USER, "wid": inb.word_id, "g": inb.grade})

        # update schedule (Leitner)
        uw = conn.execute(text("""
            SELECT stage FROM user_word WHERE user_id=:u AND word_id=:wid
        """), {"u": LOCAL_USER, "wid": inb.word_id}).fetchone()
        if uw is None:
            raise HTTPException(404, "user_word not found")

        stage = 1 if inb.grade <= 2 else min(5, uw.stage + 1)
        interval = STAGE_INTERVAL.get(stage, 14)
        due = (date.today() + timedelta(days=interval)).isoformat()
        conn.execute(text("""
            UPDATE user_word
               SET stage=:s, interval_days=:iv, due_date=:due
             WHERE user_id=:u AND word_id=:wid
        """), {"s": stage, "iv": interval, "due": due, "u": LOCAL_USER, "wid": inb.word_id})
    return {"ok": True}
