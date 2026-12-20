import { useCitations } from "../hooks/useCitations";
import type { Citation } from "../api/types";

function CitationCard({ c }: { c: Citation }) {
  return (
    <div className="cite-card">
      <div className="title">{c.title || c.raw.slice(0, 80)}</div>
      {c.title && <div className="raw">{c.raw}</div>}
      <div className={`status ${c.status}`}>
        <span className="dot" />
        {c.status}
      </div>
      {c.summary && <div className="summary" style={{ marginTop: 8 }}>{c.summary.summary}</div>}
      {c.error && (
        <div className="summary" style={{ marginTop: 8, color: "var(--danger)" }}>
          {c.error}
        </div>
      )}
    </div>
  );
}

export function CitationsSidebar({ body }: { body: string }) {
  const { citations, running, error, start } = useCitations(body);

  return (
    <aside className="sidebar">
      <h2>Cited papers</h2>
      <button className="btn" onClick={start} disabled={running}>
        {running ? "Summarizing…" : "Find & summarize citations"}
      </button>
      {error && <p style={{ color: "var(--danger)", fontSize: 13, marginTop: 12 }}>{error}</p>}
      <div style={{ marginTop: 16 }}>
        {citations.map((c) => (
          <CitationCard key={c.id} c={c} />
        ))}
      </div>
    </aside>
  );
}
