"use client";
import { useState } from "react";
const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export default function AddPage() {
  const [collection, setCollection] = useState("general");
  const [lemma, setLemma] = useState("");
  const [meaning, setMeaning] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const r = await fetch(`${API}/api/words/`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ collection, lemma, meaning: meaning || null })
    });
    if (!r.ok) alert("Failed");
    else { setLemma(""); setMeaning(""); }
  }

  return (
    <section className="card">
      <h1 className="h1">Add item</h1>
      <p className="help">Group items by <b>collection</b> (like a folder or topic).</p>

      <form className="form" onSubmit={submit}>
        <div>
          <label className="label" htmlFor="collection">Collection</label>
          <input
            id="collection"
            className="input"
            value={collection}
            onChange={e=>setCollection(e.target.value)}
            placeholder="e.g. shell, yoga, french, algorithms"
            required
          />
        </div>

        <div>
          <label className="label" htmlFor="lemma">Lemma / concept</label>
          <input
            id="lemma"
            className="input"
            value={lemma}
            onChange={e=>setLemma(e.target.value)}
            placeholder="What are you learning?"
            required
          />
        </div>

        <div>
          <label className="label" htmlFor="meaning">Meaning / note (optional)</label>
          <input
            id="meaning"
            className="input"
            value={meaning}
            onChange={e=>setMeaning(e.target.value)}
            placeholder="Definition, hint, example…"
          />
        </div>

        <button className="button" type="submit">Save</button>
      </form>
    </section>
  );
}
