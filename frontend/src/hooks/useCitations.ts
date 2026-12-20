import { useCallback, useRef, useState } from "react";
import { extractCitations, getJob, streamJobUrl, summarizeCitations } from "../api/client";
import type { Citation, CitationJob } from "../api/types";

function isTerminal(cs: Citation[]): boolean {
  return cs.length > 0 && cs.every((c) => c.status === "done" || c.status === "error");
}

/**
 * Extracts references from the paper text, kicks off the background summarization
 * job, and streams results in as each Celery task finishes — via SSE, with a
 * polling fallback if the event stream can't be used.
 */
export function useCitations(body: string) {
  const [citations, setCitations] = useState<Citation[]>([]);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | undefined>();
  const esRef = useRef<EventSource | null>(null);
  const pollRef = useRef<number | null>(null);
  const doneRef = useRef(false);

  const cleanup = useCallback(() => {
    esRef.current?.close();
    esRef.current = null;
    if (pollRef.current) {
      clearTimeout(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const poll = useCallback(
    (jobId: string) => {
      const tick = async () => {
        try {
          const job = await getJob(jobId);
          setCitations(job.citations);
          if (isTerminal(job.citations)) {
            setRunning(false);
            return;
          }
        } catch {
          /* transient; keep polling */
        }
        pollRef.current = window.setTimeout(tick, 1200);
      };
      void tick();
    },
    [],
  );

  const subscribe = useCallback(
    (jobId: string) => {
      cleanup();
      doneRef.current = false;
      const es = new EventSource(streamJobUrl(jobId));
      esRef.current = es;
      es.onmessage = (ev) => {
        const job = JSON.parse(ev.data) as CitationJob;
        setCitations(job.citations);
      };
      es.addEventListener("done", () => {
        doneRef.current = true;
        setRunning(false);
        cleanup();
      });
      es.onerror = () => {
        if (doneRef.current) return;
        cleanup();
        poll(jobId); // fall back to polling (e.g. SSE blocked by a proxy)
      };
    },
    [cleanup, poll],
  );

  const start = useCallback(async () => {
    setError(undefined);
    setRunning(true);
    setCitations([]);
    try {
      const refs = await extractCitations(body);
      if (refs.length === 0) {
        setError("No references section found in this paper.");
        setRunning(false);
        return;
      }
      const job = await summarizeCitations({ paper_id: "local", citations: refs });
      setCitations(job.citations);
      subscribe(job.job_id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start summarization");
      setRunning(false);
    }
  }, [body, subscribe]);

  return { citations, running, error, start };
}
