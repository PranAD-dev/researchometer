import type { ExplainState } from "../hooks/useExplain";

interface Props {
  state: ExplainState;
  onClose: () => void;
}

export function ExplanationPopover({ state, onClose }: Props) {
  if (!state.open || !state.anchor) return null;
  const { data } = state;

  return (
    <div className="popover" style={{ top: state.anchor.top, left: state.anchor.left }}>
      <button className="close" onClick={onClose} aria-label="Close">
        ×
      </button>
      <div className="term">{state.term}</div>

      {state.loading && <div className="body">Explaining…</div>}
      {state.error && (
        <div className="body" style={{ color: "var(--danger)" }}>
          {state.error}
        </div>
      )}

      {data && (
        <>
          <div className="body">{data.explanation}</div>
          <div className="meta">
            <span className={`pill ${data.cached ? "hit" : "cold"}`}>
              {data.cached ? "cached · ~10ms" : "fresh"}
            </span>
            <span className="pill">{data.model}</span>
            <span className="pill">{data.latency_ms} ms</span>
            {!data.cached && <span className="pill">${data.est_cost_usd.toFixed(5)}</span>}
          </div>
        </>
      )}
    </div>
  );
}
