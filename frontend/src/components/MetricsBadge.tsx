import { useEffect, useState } from "react";
import { getMetrics } from "../api/client";
import type { Metrics } from "../api/types";

export function MetricsBadge() {
  const [m, setM] = useState<Metrics | null>(null);

  useEffect(() => {
    let active = true;
    const tick = async () => {
      try {
        const data = await getMetrics();
        if (active) setM(data);
      } catch {
        /* backend may be down; badge just stays hidden */
      }
    };
    void tick();
    const id = setInterval(tick, 4000);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, []);

  if (!m || m.total_requests === 0) return null;

  return (
    <div className="metrics">
      <div className="metric">
        <b>{(m.hit_rate * 100).toFixed(0)}%</b>
        <span>cache hits</span>
      </div>
      <div className="metric">
        <b>{m.cost_reduction_pct.toFixed(0)}%</b>
        <span>cost saved</span>
      </div>
      <div className="metric">
        <b>{m.avg_cached_latency_ms.toFixed(0)}ms</b>
        <span>cached lookup</span>
      </div>
    </div>
  );
}
