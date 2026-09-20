"use client";

import { useEffect, useState } from "react";
import { Shield, Clock, CheckCircle2, AlertCircle } from "lucide-react";
import { AuditEvent, fetchAuditLogs } from "@/lib/api";

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditEvent[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const data = await fetchAuditLogs();
      setLogs(data);
      setLoading(false);
    }
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="border-b border-border pb-5">
        <h2 className="text-xl font-bold tracking-tight text-accent">Compliance Audit Ledger</h2>
        <p className="text-sm text-secondary mt-1">
          Immutable log of all investigation dispatches, affirmative consent verifications, and cryptographic purges.
        </p>
      </div>

      <div className="bg-surface rounded-lg border border-border overflow-hidden">
        <div className="p-4 border-b border-border bg-base/50 flex items-center justify-between">
          <span className="text-xs font-bold uppercase text-secondary tracking-wider">Audit Trail (Append-Only)</span>
          <span className="text-xs text-secondary">{logs.length} logged events</span>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-secondary">Loading audit events...</div>
        ) : logs.length === 0 ? (
          <div className="p-8 text-center text-sm text-secondary">No audit records logged yet.</div>
        ) : (
          <div className="divide-y divide-border">
            {logs.map((event) => (
              <div key={event.id} className="p-4 flex items-center justify-between hover:bg-base/30 transition-colors">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className="font-mono text-xs font-bold text-accent">{event.action}</span>
                    <span
                      className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                        event.outcome === "SUCCESS"
                          ? "bg-success/10 text-success"
                          : "bg-danger/10 text-danger"
                      }`}
                    >
                      {event.outcome}
                    </span>
                  </div>
                  <p className="text-xs text-secondary">
                    Resource: <span className="font-medium text-text">{event.resource_type} ({event.resource_id.slice(0, 8)}...)</span>
                  </p>
                </div>

                <div className="text-right space-y-1">
                  <span className="text-xs text-secondary font-mono">
                    {new Date(event.timestamp).toLocaleString()}
                  </span>
                  <div className="text-[11px] text-support">Actor: {event.actor_id}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
