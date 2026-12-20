import { useState } from "react";
import { ExplanationPopover } from "./components/ExplanationPopover";
import { Reader } from "./components/Reader";
import { useExplain } from "./hooks/useExplain";

interface LoadedPaper {
  title: string;
  body: string;
}

export default function App() {
  const [draft, setDraft] = useState("");
  const [paper, setPaper] = useState<LoadedPaper | null>(null);
  const { state, run, close } = useExplain(paper?.title);

  function startReading() {
    const body = draft.trim();
    if (!body) return;
    const title = body.split("\n")[0].slice(0, 120) || "Untitled paper";
    setPaper({ title, body });
  }

  function reset() {
    setPaper(null);
    close();
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          Researcho<span>Meter</span>
        </div>
        <div className="spacer" />
        {paper && (
          <button className="btn subtle" onClick={reset}>
            New paper
          </button>
        )}
      </header>

      <main className="layout">
        <div className="reader-wrap">
          {paper ? (
            <Reader title={paper.title} body={paper.body} onExplain={run} />
          ) : (
            <div className="reader empty-reader">
              <h1>Load a paper</h1>
              <textarea
                placeholder="Paste the text of a paper here, then select any term to explain it…"
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
              />
              <div style={{ marginTop: 14 }}>
                <button className="btn" onClick={startReading} disabled={!draft.trim()}>
                  Start reading
                </button>
              </div>
            </div>
          )}
        </div>
      </main>

      <ExplanationPopover state={state} onClose={close} />
    </div>
  );
}
