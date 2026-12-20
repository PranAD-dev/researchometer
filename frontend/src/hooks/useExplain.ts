import { useCallback, useState } from "react";
import { explain } from "../api/client";
import type { ExplanationResponse } from "../api/types";

export interface Anchor {
  top: number;
  left: number;
}

export interface ExplainState {
  open: boolean;
  loading: boolean;
  term: string;
  data?: ExplanationResponse;
  error?: string;
  anchor?: Anchor;
}

const CLOSED: ExplainState = { open: false, loading: false, term: "" };

export function useExplain(paperTitle?: string) {
  const [state, setState] = useState<ExplainState>(CLOSED);

  const run = useCallback(
    async (term: string, context: string, anchor: Anchor) => {
      setState({ open: true, loading: true, term, anchor });
      try {
        const data = await explain({ term, context, paper_title: paperTitle });
        setState({ open: true, loading: false, term, data, anchor });
      } catch (e) {
        setState({
          open: true,
          loading: false,
          term,
          error: e instanceof Error ? e.message : "Something went wrong",
          anchor,
        });
      }
    },
    [paperTitle],
  );

  const close = useCallback(() => setState(CLOSED), []);

  return { state, run, close };
}
