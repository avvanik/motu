"use client";
import { useEffect, useState } from "react";
const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

type Item = { id:number; lemma:string; meaning?:string | null };

export default function LearnPage() {
  const [items, setItems] = useState<Item[]>([]);
  const [i, setI] = useState(0);
  const [reveal, setReveal] = useState(false);

  useEffect(() => {
    fetch(`${API}/api/learn/next?limit=20`).then(r=>r.json()).then(setItems);
  }, []);

  async function grade(g:number) {
    const w = items[i];
    await fetch(`${API}/api/review/`, {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body: JSON.stringify({ word_id: w.id, grade: g })
    });
    setReveal(false);
    setI(prev => prev + 1);
  }

  if (i >= items.length) {
    return <section className="card"><h1 className="h1">All done for today 🎉</h1></section>;
  }

  const w = items[i];

  return (
    <section className="card">
      <h1 className="h1">Learn</h1>
      <div style={{ marginTop: 6, fontSize: 22, fontWeight: 700 }}>{w.lemma}</div>

      {!reveal ? (
        <button className="button" style={{ marginTop: 14, width: "auto" }} onClick={()=>setReveal(true)}>
          Reveal
        </button>
      ) : (
        <>
          <div style={{ marginTop: 12 }}>{w.meaning ?? <i className="help">No meaning yet</i>}</div>
          <div className="actions">
            <button className="btn-ghost" onClick={()=>grade(0)}>Again</button>
            <button className="btn-ghost" onClick={()=>grade(2)}>Hard</button>
            <button className="btn-ghost" onClick={()=>grade(4)}>Good</button>
            <button className="btn-ghost" onClick={()=>grade(5)}>Easy</button>
          </div>
        </>
      )}
    </section>
  );
}