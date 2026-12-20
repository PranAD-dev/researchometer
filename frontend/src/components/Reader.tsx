import { useMemo, useRef, type ReactNode } from "react";
import type { Anchor } from "../hooks/useExplain";

interface Props {
  title: string;
  body: string;
  terms?: string[];
  onExplain: (term: string, context: string, anchor: Anchor) => void;
}

const CONTEXT_RADIUS = 450;
const POPOVER_WIDTH = 340;

function clampedAnchor(left: number, top: number): Anchor {
  const maxLeft = window.scrollX + window.innerWidth - POPOVER_WIDTH - 16;
  return { top, left: Math.max(window.scrollX + 12, Math.min(left, maxLeft)) };
}

function isWordStart(body: string, i: number): boolean {
  return i === 0 || !/[A-Za-z0-9]/.test(body[i - 1]);
}

/** Character window of the body surrounding a known offset. */
function windowAt(body: string, start: number, len: number): string {
  return body.slice(Math.max(0, start - CONTEXT_RADIUS), Math.min(body.length, start + len + CONTEXT_RADIUS));
}

export function Reader({ title, body, terms, onExplain }: Props) {
  const bodyRef = useRef<HTMLDivElement>(null);

  const pickTerm = (term: string, start: number, el: HTMLElement) => {
    el.classList.remove("pulse");
    // reflow so the animation re-triggers on repeated clicks
    void el.offsetWidth;
    el.classList.add("pulse");
    const rect = el.getBoundingClientRect();
    onExplain(term, windowAt(body, start, term.length), clampedAnchor(rect.left + window.scrollX, rect.bottom + window.scrollY + 8));
  };

  // Pre-render the body with key terms wrapped as clickable marks (longest-first,
  // word-start-anchored, so phrases win over their substrings).
  const rendered = useMemo<ReactNode>(() => {
    if (!terms || terms.length === 0) return body;
    const sorted = [...terms].sort((a, b) => b.length - a.length);
    const lower = body.toLowerCase();
    const nodes: ReactNode[] = [];
    let i = 0;
    let plainStart = 0;
    let key = 0;

    while (i < body.length) {
      const match =
        isWordStart(body, i) && sorted.find((t) => lower.startsWith(t.toLowerCase(), i));
      if (match) {
        if (plainStart < i) nodes.push(body.slice(plainStart, i));
        const text = body.slice(i, i + match.length);
        const start = i;
        nodes.push(
          <mark
            key={key++}
            className="term"
            onClick={(e) => pickTerm(text, start, e.currentTarget)}
          >
            {text}
          </mark>,
        );
        i += match.length;
        plainStart = i;
      } else {
        i += 1;
      }
    }
    if (plainStart < body.length) nodes.push(body.slice(plainStart));
    return nodes;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [body, terms]);

  function handleMouseUp() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !bodyRef.current) return;
    const term = sel.toString().trim();
    if (term.length < 1 || term.length > 200) return;

    const range = sel.getRangeAt(0);
    if (!bodyRef.current.contains(range.commonAncestorContainer)) return;

    const pre = document.createRange();
    pre.selectNodeContents(bodyRef.current);
    pre.setEnd(range.startContainer, range.startOffset);
    const context = windowAt(body, pre.toString().length, term.length);
    const rect = range.getBoundingClientRect();
    onExplain(term, context, clampedAnchor(rect.left + window.scrollX, rect.bottom + window.scrollY + 8));
  }

  return (
    <div className="reader">
      <h1>{title}</h1>
      {terms && terms.length > 0 && (
        <div className="reader-legend">
          <span className="legend-mark" /> Pre-highlighted terms — click one, or select any text.
        </div>
      )}
      <div className="paper-body" ref={bodyRef} onMouseUp={handleMouseUp}>
        {rendered}
      </div>
    </div>
  );
}
