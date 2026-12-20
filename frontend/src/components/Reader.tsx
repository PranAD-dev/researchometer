import { useRef } from "react";
import type { Anchor } from "../hooks/useExplain";

interface Props {
  title: string;
  body: string;
  onExplain: (term: string, context: string, anchor: Anchor) => void;
}

const CONTEXT_RADIUS = 450;

/** Character window of the container's text surrounding the selection range. */
function contextAround(container: HTMLElement, range: Range): string {
  const pre = document.createRange();
  pre.selectNodeContents(container);
  pre.setEnd(range.startContainer, range.startOffset);
  const startOffset = pre.toString().length;
  const full = container.textContent ?? "";
  const start = Math.max(0, startOffset - CONTEXT_RADIUS);
  const end = Math.min(full.length, startOffset + range.toString().length + CONTEXT_RADIUS);
  return full.slice(start, end);
}

export function Reader({ title, body, onExplain }: Props) {
  const bodyRef = useRef<HTMLDivElement>(null);

  function handleMouseUp() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !bodyRef.current) return;
    const term = sel.toString().trim();
    if (term.length < 1 || term.length > 200) return;

    const range = sel.getRangeAt(0);
    if (!bodyRef.current.contains(range.commonAncestorContainer)) return;

    const rect = range.getBoundingClientRect();
    onExplain(term, contextAround(bodyRef.current, range), {
      top: rect.bottom + window.scrollY + 8,
      left: rect.left + window.scrollX,
    });
  }

  return (
    <div className="reader">
      <h1>{title}</h1>
      <div className="paper-body" ref={bodyRef} onMouseUp={handleMouseUp}>
        {body}
      </div>
    </div>
  );
}
