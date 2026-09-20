"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, ArrowRight, Shield, AlertTriangle, CheckCircle2, Clock } from "lucide-react";
import { fetchRuns, RunSummary } from "@/lib/api";

export default function DashboardPage() {
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const data = await fetchRuns();
      setRuns(data);
      setLoading(false);
    }
    load();
  }, []);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between border-b border-border pb-5">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-accent">Active Investigations</h2>
          <p className="text-sm text-secondary mt-1">
            Consented multi-platform footprint intelligence and candidate entity correlation.
          </p>
        </div>
        <Link
          href="/runs/new"
          className="inline-flex items-center space-x-2 px-4 py-2 bg-accent text-white rounded-md text-sm font-medium hover:bg-black transition-colors shadow-sm"
        >
          <Plus className="w-4 h-4" />
          <span>New Investigation</span>
        </Link>
      </div>

      {/* Operational Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-surface rounded-lg border border-border">
          <span className="text-xs text-secondary font-medium">Total Investigations</span>
          <p className="text-2xl font-bold text-accent mt-1">{runs.length}</p>
        </div>
        <div className="p-4 bg-surface rounded-lg border border-border">
          <span className="text-xs text-secondary font-medium">Evaluation Fixtures</span>
          <p className="text-2xl font-bold text-success mt-1">21 Profiles Ready</p>
        </div>
        <div className="p-4 bg-surface rounded-lg border border-border">
          <span className="text-xs text-secondary font-medium">Approved Sources</span>
          <p className="text-2xl font-bold text-accent mt-1">5 Adapters</p>
        </div>
        <div className="p-4 bg-surface rounded-lg border border-border">
          <span className="text-xs text-secondary font-medium">Privacy Status</span>
          <p className="text-2xl font-bold text-accent mt-1">Enforced</p>
        </div>
      </div>

      {/* Quick Evaluation Triggers */}
      <div className="p-4 bg-surface rounded-lg border border-border space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xs font-semibold uppercase text-secondary tracking-wider">
              Instant Evaluation Benchmarks
            </h3>
            <p className="text-xs text-secondary mt-0.5">
              Launch pre-calibrated evaluation subjects or test the anti-merge collision rule.
            </p>
          </div>
          <Link
            href="/runs/new"
            className="text-xs font-semibold text-accent hover:underline flex items-center space-x-1"
          >
            <span>Browse 20+ Fake Personas with Images</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <Link
            href="/runs/new?fixture=alex_vance"
            className="p-3 bg-base/50 hover:bg-base rounded-md border border-border flex items-center justify-between group transition-colors"
          >
            <div>
              <span className="text-sm font-semibold text-text">Alexander Vance (Primary Vertical Slice)</span>
              <p className="text-xs text-secondary mt-0.5">
                Multi-platform consensus across GitHub, LinkedIn, YouTube, and conference keynotes.
              </p>
            </div>
            <ArrowRight className="w-4 h-4 text-support group-hover:text-accent transition-colors" />
          </Link>

          <Link
            href="/runs/new?fixture=alex_vance_ambiguous"
            className="p-3 bg-base/50 hover:bg-base rounded-md border border-border flex items-center justify-between group transition-colors"
          >
            <div>
              <span className="text-sm font-semibold text-text">Alex Vance (Homonym Collision / Ambiguity)</span>
              <p className="text-xs text-secondary mt-0.5">
                Tests false-match robustness: detects two individuals with same name and prevents false merge.
              </p>
            </div>
            <ArrowRight className="w-4 h-4 text-support group-hover:text-accent transition-colors" />
          </Link>
        </div>
      </div>

      {/* Recent Investigations Table */}
      <div className="bg-surface rounded-lg border border-border overflow-hidden">
        <div className="px-5 py-4 border-b border-border">
          <h3 className="text-sm font-semibold text-accent">Recent Investigation Runs</h3>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-secondary">Loading investigations...</div>
        ) : runs.length === 0 ? (
          <div className="p-12 text-center space-y-3">
            <Shield className="w-8 h-8 text-support mx-auto" />
            <p className="text-sm font-medium text-text">No active investigations found</p>
            <p className="text-xs text-secondary max-w-sm mx-auto">
              Initiate your first investigation or launch an evaluation fixture to generate candidate entities and evidence graphs.
            </p>
            <Link
              href="/runs/new"
              className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 bg-accent text-white rounded-md text-xs font-medium hover:bg-black transition-colors mt-2"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Launch First Run</span>
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-border">
            {runs.map((run) => (
              <div key={run.id} className="p-4 flex items-center justify-between hover:bg-base/30 transition-colors">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className="font-semibold text-sm text-text">{run.target_name || "Unnamed Investigation"}</span>
                    <span
                      className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold ${
                        run.status === "COMPLETED"
                          ? "bg-success/10 text-success"
                          : run.status === "RUNNING"
                          ? "bg-warning/10 text-warning animate-pulse"
                          : "bg-base text-secondary"
                      }`}
                    >
                      {run.status}
                    </span>
                  </div>
                  <div className="flex items-center space-x-3 text-xs text-secondary">
                    <span className="flex items-center space-x-1">
                      <Clock className="w-3 h-3" />
                      <span>{new Date(run.created_at).toLocaleString()}</span>
                    </span>
                    <span>•</span>
                    <span className="font-mono text-[11px]">{run.id.slice(0, 8)}...</span>
                  </div>
                </div>

                <Link
                  href={`/runs/${run.id}`}
                  className="inline-flex items-center space-x-1 text-xs font-medium text-accent hover:underline px-3 py-1.5 rounded-md hover:bg-base transition-colors"
                >
                  <span>Open Investigation</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
