"use client";

import { Shield, Lock, Trash2, CheckCircle2, Clock, Globe } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="max-w-3xl space-y-6">
      <div className="border-b border-border pb-5">
        <h2 className="text-xl font-bold tracking-tight text-accent">Privacy & Source Policy Controls</h2>
        <p className="text-sm text-secondary mt-1">
          Automated data retention schedules, SSRF isolation controls, and approved source allowlists.
        </p>
      </div>

      {/* Automated Data Retention Schedules */}
      <div className="bg-surface rounded-lg border border-border p-5 space-y-4">
        <div className="flex items-center space-x-2 text-accent">
          <Clock className="w-5 h-5" />
          <h3 className="text-sm font-bold uppercase tracking-wider">Automated Retention & Shredding Schedules</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
          <div className="p-4 bg-base/50 rounded-md border border-border space-y-1">
            <span className="text-xs font-semibold text-secondary">Raw Seed Images (Input Artifacts)</span>
            <div className="text-lg font-bold text-text">24 Hours TTL</div>
            <p className="text-[11px] text-secondary">
              Automatically scheduled for cryptographic deletion 24 hours after run initiation.
            </p>
          </div>

          <div className="p-4 bg-base/50 rounded-md border border-border space-y-1">
            <span className="text-xs font-semibold text-secondary">Derived Intelligence Reports & Graphs</span>
            <div className="text-lg font-bold text-text">72 Hours TTL</div>
            <p className="text-[11px] text-secondary">
              Persisted strictly for evaluation checkpoints; auto-purged upon expiration.
            </p>
          </div>
        </div>
      </div>

      {/* Approved Public Source Allowlists */}
      <div className="bg-surface rounded-lg border border-border p-5 space-y-4">
        <div className="flex items-center space-x-2 text-accent">
          <Globe className="w-5 h-5" />
          <h3 className="text-sm font-bold uppercase tracking-wider">Approved Public Source Adapters</h3>
        </div>

        <p className="text-xs text-secondary leading-relaxed">
          The system strictly restricts discovery to configured public endpoints. Unapproved scraping, private-account harvesting, and breach dump ingestion are blocked at the network level.
        </p>

        <div className="divide-y divide-border pt-1">
          {[
            { name: "GitHub Public REST API", id: "github", status: "Active / Rate-Limited" },
            { name: "LinkedIn Public Directory", id: "linkedin_public", status: "Active / Public Only" },
            { name: "YouTube Conference & Channel Directory", id: "youtube", status: "Active / Verified Channels" },
            { name: "Public Hackathon & Event Rosters", id: "event_profile", status: "Active / Consented Rosters" },
            { name: "Corporate Team & About Rosters", id: "company_roster", status: "Active / Canonical Domains" },
          ].map((src) => (
            <div key={src.id} className="py-2.5 flex items-center justify-between text-xs">
              <span className="font-semibold text-text">{src.name}</span>
              <span className="text-secondary font-mono flex items-center space-x-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-success" />
                <span>{src.status}</span>
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Network & SSRF Shield */}
      <div className="bg-surface rounded-lg border border-border p-5 space-y-3">
        <div className="flex items-center space-x-2 text-accent">
          <Lock className="w-5 h-5" />
          <h3 className="text-sm font-bold uppercase tracking-wider">SSRF Egress Shield & Network Isolation</h3>
        </div>
        <p className="text-xs text-secondary leading-relaxed">
          All background discovery worker egress passes through pre-flight DNS and IP validation. Outbound traffic to private CIDRs (<code>10.0.0.0/8</code>, <code>192.168.0.0/16</code>, <code>127.0.0.0/8</code>, and <code>169.254.169.254</code>) is actively blocked.
        </p>
      </div>
    </div>
  );
}
