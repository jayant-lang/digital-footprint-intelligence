"use client";

import { X, ExternalLink, ShieldCheck, Hash, Calendar, Globe } from "lucide-react";
import { EvidenceRecord } from "@/lib/api";

interface Props {
  evidence: EvidenceRecord | null;
  onClose: () => void;
}

export default function EvidenceModal({ evidence, onClose }: Props) {
  if (!evidence) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
      <div className="bg-surface rounded-lg border border-border shadow-xl max-w-xl w-full overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-border bg-base/50">
          <div className="flex items-center space-x-2">
            <ShieldCheck className="w-5 h-5 text-accent" />
            <h3 className="text-sm font-semibold text-text">Cryptographic Evidence Provenance</h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 text-support hover:text-text rounded-md hover:bg-base transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Content */}
        <div className="p-5 space-y-4 text-sm">
          {/* Claim Box */}
          <div>
            <span className="text-xs font-semibold uppercase text-secondary tracking-wider">Material Claim</span>
            <div className="mt-1 p-3 bg-base rounded-md border border-border font-medium text-text">
              {evidence.claim_reference}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            {/* Claim Type */}
            <div className="p-3 bg-base/40 rounded-md border border-border">
              <span className="text-xs text-secondary">Claim Type</span>
              <p className="font-semibold text-text mt-0.5">{evidence.claim_type}</p>
            </div>

            {/* Verification Status */}
            <div className="p-3 bg-base/40 rounded-md border border-border">
              <span className="text-xs text-secondary">Verification Status</span>
              <p className="mt-0.5">
                <span
                  className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold ${
                    evidence.verification_status === "CORROBORATED"
                      ? "bg-success/10 text-success"
                      : evidence.verification_status === "CONFLICTING"
                      ? "bg-danger/10 text-danger"
                      : "bg-warning/10 text-warning"
                  }`}
                >
                  {evidence.verification_status}
                </span>
              </p>
            </div>
          </div>

          {/* Canonical Source URL */}
          <div className="space-y-1">
            <span className="text-xs text-secondary flex items-center space-x-1">
              <Globe className="w-3.5 h-3.5" />
              <span>Canonical Source URL</span>
            </span>
            <div className="flex items-center justify-between p-2.5 bg-base rounded-md border border-border text-xs">
              <span className="truncate max-w-sm font-mono text-text">{evidence.evidence_url}</span>
              <a
                href={evidence.evidence_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-1 text-accent hover:underline font-medium"
              >
                <span>Open</span>
                <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>

          {/* Observation Timestamp */}
          <div className="flex items-center space-x-2 text-xs text-secondary">
            <Calendar className="w-3.5 h-3.5" />
            <span>Retrieved at: {new Date(evidence.observed_at).toUTCString()}</span>
          </div>

          {/* SHA-256 Hash */}
          <div className="space-y-1">
            <span className="text-xs text-secondary flex items-center space-x-1">
              <Hash className="w-3.5 h-3.5" />
              <span>Content SHA-256 Provenance Hash</span>
            </span>
            <div className="p-2.5 bg-base rounded-md border border-border font-mono text-[11px] text-secondary break-all">
              {evidence.excerpt_hash}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="px-5 py-3 bg-base/50 border-t border-border flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-accent text-white rounded-md text-xs font-medium hover:bg-black transition-colors"
          >
            Close Provenance
          </button>
        </div>
      </div>
    </div>
  );
}
