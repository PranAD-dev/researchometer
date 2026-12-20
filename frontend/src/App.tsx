import { useState } from "react";
import { CitationsSidebar } from "./components/CitationsSidebar";
import { ExplanationPopover } from "./components/ExplanationPopover";
import { KeySettings } from "./components/KeySettings";
import { MetricsBadge } from "./components/MetricsBadge";
import { Reader } from "./components/Reader";
import { useExplain, type Anchor } from "./hooks/useExplain";
import { hasKey, loadByok } from "./lib/byok";

interface LoadedPaper {
  title: string;
  body: string;
}

export default function App() {
  const [draft, setDraft] = useState("");
  const [paper, setPaper] = useState<LoadedPaper | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [keySet, setKeySet] = useState(hasKey());
  const { state, run, close } = useExplain(paper?.title);

  function startReading() {
    const body = draft.trim();
    if (!body) return;
    const title = body.split("\n")[0].slice(0, 120) || "Untitled paper";
    setPaper({ title, body });
  }

  function onExplain(term: string, context: string, anchor: Anchor) {
    if (!keySet) {
      setShowSettings(true);
      return;
    }
    void run(term, context, anchor);
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          Researcho<span>Meter</span>
        </div>
        <div className="spacer" />
        <MetricsBadge />
        <button className="btn subtle" onClick={() => setShowSettings(true)}>
          {keySet ? `Key · ${loadByok().provider}` : "Set API key"}
        </button>
        {paper && (
          <button
            className="btn subtle"
            onClick={() => {
              setPaper(null);
              close();
            }}
          >
            New paper
          </button>
        )}
      </header>

      <main className="layout">
        <div className="reader-wrap">
          {paper ? (
            <Reader title={paper.title} body={paper.body} onExplain={onExplain} />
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

        {paper && <CitationsSidebar body={paper.body} />}
      </main>

      <ExplanationPopover state={state} onClose={close} />

      {showSettings && (
        <KeySettings onClose={() => setShowSettings(false)} onSaved={() => setKeySet(hasKey())} />
      )}
    </div>
  );
}
