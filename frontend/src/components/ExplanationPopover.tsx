import { useEffect, useState } from "react";
import type { ExplainState } from "../hooks/useExplain";

interface Props {
  state: ExplainState;
  onClose: () => void;
}

/** Reveal the explanation character-by-character once it arrives (~0.5s total). */
function useTypewriter(text: string | undefined): { shown: string; done: boolean } {
  const [count, setCount] = useState(0);
  useEffect(() => {
    if (!text) {
      setCount(0);
      return;
    }
    setCount(0);
    const step = Math.max(2, Math.ceil(text.length / 40));
    let n = 0;
    const id = setInterval(() => {
      n = Math.min(text.length, n + step);
      setCount(n);
      if (n >= text.length) clearInterval(id);
    }, 16);
    return () => clearInterval(id);
  }, [text]);
  return { shown: text ? text.slice(0, count) : "", done: !!text && count >= text.length };
}

export function ExplanationPopover({ state, onClose }: Props) {
  const { data } = state;
  const { shown, done } = useTypewriter(data?.explanation);

  if (!state.open || !state.anchor) return null;

  return (
    <div className="popover" style={{ top: state.anchor.top, left: state.anchor.left }}>
      <button className="close" onClick={onClose} aria-label="Close">
        ×
      </button>
      <div className="term">{state.term}</div>

      {state.loading && (
        <div className="skeleton" aria-label="Loading explanation">
          <span className="skeleton-line" />
          <span className="skeleton-line" />
          <span className="skeleton-line short" />
        </div>
      )}

      {state.error && (
        <div className="body" style={{ color: "var(--danger)" }}>
          {state.error}
        </div>
      )}

      {data && (
        <>
          <div className="body">
            {shown}
            {!done && <span className="caret" />}
          </div>
          {done && (
            <div className="meta">
              <span className={`pill ${data.cached ? "hit" : "cold"}`}>
                {data.cached ? "cached · ~10ms" : "fresh"}
              </span>
              <span className="pill">{data.model}</span>
              <span className="pill">{data.latency_ms} ms</span>
              {!data.cached && <span className="pill">${data.est_cost_usd.toFixed(5)}</span>}
            </div>
          )}
        </>
      )}
    </div>
  );
}
