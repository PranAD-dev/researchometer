import { useState } from "react";

export default function App() {
  const [text, setText] = useState("");

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          Researcho<span>Meter</span>
        </div>
        <div className="spacer" />
      </header>

      <main className="layout">
        <div className="reader-wrap">
          <div className="reader empty-reader">
            <h1>Load a paper</h1>
            <textarea
              placeholder="Paste the text of a paper here to start reading…"
              value={text}
              onChange={(e) => setText(e.target.value)}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
