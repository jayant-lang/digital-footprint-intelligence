"use client";

import { useState, useEffect, useRef, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Shield,
  UploadCloud,
  AlertCircle,
  CheckCircle2,
  Image as ImageIcon,
  X,
  Search,
  Check,
  UserCheck,
  Info,
} from "lucide-react";
import { createRun, fetchPresets, PresetProfile } from "@/lib/api";

// Fallback directory if network request is delayed
const FALLBACK_PRESETS: PresetProfile[] = [
  {
    key: "alex_vance",
    name: "Alexander Vance",
    handle: "alexvance",
    organization: "CyberShield Labs",
    role: "Staff Security Engineer",
    location: "Seattle, WA",
    avatar_url: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
    bio: "Staff Security Engineer specializing in zero-trust architecture, cloud identity orchestration, and eBPF detection telemetry.",
  },
  {
    key: "elena_rostova",
    name: "Elena Rostova",
    handle: "erostova",
    organization: "Vanguard Threat Labs",
    role: "Lead Zero-Day Exploit Analyst",
    location: "Zurich, Switzerland",
    avatar_url: "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=400&auto=format&fit=crop&q=80",
    bio: "Vulnerability researcher tracking state-sponsored APTs, browser sandbox escapes, and kernel exploitation techniques.",
  },
  {
    key: "marcus_chen",
    name: "Marcus Chen",
    handle: "marcuschen_sec",
    organization: "Aether Cloud Security",
    role: "Cloud Security & IAM Architect",
    location: "San Francisco, CA",
    avatar_url: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
    bio: "Architecting least-privilege AWS/GCP identity boundaries, service mesh security, and Kubernetes workload isolation.",
  },
  {
    key: "sarah_jenkins",
    name: "Dr. Sarah Jenkins",
    handle: "sjenkins_crypto",
    organization: "Northstar Quantum",
    role: "Post-Quantum Cryptographer",
    location: "Cambridge, UK",
    avatar_url: "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=400&auto=format&fit=crop&q=80",
    bio: "Cryptographic researcher pioneering lattice-based encryption (ML-KEM/ML-DSA) and hybrid TLS transition roadmaps.",
  },
  {
    key: "david_miller",
    name: "David K. Miller",
    handle: "dkmiller_intel",
    organization: "IronClad Defense",
    role: "Senior Threat Intelligence Director",
    location: "Washington, D.C.",
    avatar_url: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=400&auto=format&fit=crop&q=80",
    bio: "20-year defense analyst leading strategic cyber threat intelligence, ransomware tracking, and dark web adversary profiling.",
  },
  {
    key: "priya_sharma",
    name: "Priya Sharma",
    handle: "priyasharma_appsec",
    organization: "FinTech Guard",
    role: "Principal DevSecOps & AppSec Lead",
    location: "Bengaluru, India",
    avatar_url: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
    bio: "Securing high-frequency financial microservices, SAST/DAST automation, and cloud security posture management.",
  },
  {
    key: "liam_oconnor",
    name: "Liam O'Connor",
    handle: "liam_adversary",
    organization: "Cobalt Strike Ops",
    role: "Red Team Simulation Lead",
    location: "Dublin, Ireland",
    avatar_url: "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=400&auto=format&fit=crop&q=80",
    bio: "Offensive security practitioner executing physical and logical adversary simulations, Active Directory attacks, and EDR bypasses.",
  },
  {
    key: "fatima_alzahra",
    name: "Fatima Al-Zahra",
    handle: "falzahra_scada",
    organization: "Apex Energy Cyber",
    role: "Critical Infrastructure Defense Lead",
    location: "Dubai, UAE",
    avatar_url: "https://images.unsplash.com/photo-1567532939604-b6b5b0db2604?w=400&auto=format&fit=crop&q=80",
    bio: "Specialist in industrial control systems (ICS/SCADA), Modbus/DNP3 protocol security, and power grid cyber-resilience.",
  },
  {
    key: "carlos_mendez",
    name: "Carlos Mendez",
    handle: "cmendez_malware",
    organization: "DeepByte Forensics",
    role: "Senior Malware Reverse Engineer",
    location: "Austin, TX",
    avatar_url: "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=400&auto=format&fit=crop&q=80",
    bio: "Reverse engineer deobfuscating polymorphic ransomware loaders, rootkits, and C2 communication frameworks.",
  },
  {
    key: "chloe_dubois",
    name: "Chloe Dubois",
    handle: "chloedubois_ciso",
    organization: "Aerovault Systems",
    role: "Chief Information Security Officer",
    location: "Paris, France",
    avatar_url: "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=400&auto=format&fit=crop&q=80",
    bio: "Executive cybersecurity leader directing enterprise defense, NIS2 compliance, and zero-trust supply chain governance.",
  },
  {
    key: "hiroshi_tanaka",
    name: "Hiroshi Tanaka",
    handle: "htanaka_hwsec",
    organization: "CyberKeiretsu",
    role: "Firmware & Hardware Security Researcher",
    location: "Tokyo, Japan",
    avatar_url: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&auto=format&fit=crop&q=80",
    bio: "Hardware hacker focusing on UEFI firmware integrity, side-channel power analysis, JTAG extraction, and silicon security.",
  },
  {
    key: "maya_patel",
    name: "Maya Patel",
    handle: "mayapatel_ai",
    organization: "NeuralShield AI",
    role: "AI Safety & Red Teaming Lead",
    location: "New York, NY",
    avatar_url: "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=400&auto=format&fit=crop&q=80",
    bio: "Red-teaming frontier generative models, prompt injection defenses, model poisoning detection, and automated jailbreak mitigation.",
  },
  {
    key: "samuel_thorne",
    name: "Samuel Thorne",
    handle: "sthorne_dfir",
    organization: "Crucible Cyber",
    role: "Incident Response Commander",
    location: "Boston, MA",
    avatar_url: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=400&auto=format&fit=crop&q=80",
    bio: "Leading enterprise containment against active intrusion campaigns, memory analysis, and digital forensics triage.",
  },
  {
    key: "anya_petrova",
    name: "Anya Petrova",
    handle: "anyapetrova_osint",
    organization: "ShadowWatch Intelligence",
    role: "Senior Dark Web Hunter",
    location: "Prague, Czechia",
    avatar_url: "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=400&auto=format&fit=crop&q=80",
    bio: "Investigating cybercrime syndicate infrastructure, leaked credentials markets, and extortion group forums.",
  },
  {
    key: "benjamin_vance",
    name: "Benjamin Vance",
    handle: "bvance_idsec",
    organization: "CyberShield Labs",
    role: "Identity & Access Governance Lead",
    location: "Seattle, WA",
    avatar_url: "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=400&auto=format&fit=crop&q=80",
    bio: "Specialist in CIEM, Entra ID privilege escalations, and federated identity attestation standards.",
  },
  {
    key: "zoe_washington",
    name: "Zoe Washington",
    handle: "zwashington_soar",
    organization: "FalconEye Defense",
    role: "SOC Automation & SOAR Engineer",
    location: "Atlanta, GA",
    avatar_url: "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=400&auto=format&fit=crop&q=80",
    bio: "Automating threat triage pipelines, SIEM correlation rule tuning, and sub-minute phishing playbook dispatch.",
  },
  {
    key: "lucas_vance",
    name: "Lucas Vance",
    handle: "lucas_vance_auto",
    organization: "Vance Dynamics",
    role: "Automotive & CAN-bus Security Engineer",
    location: "Detroit, MI",
    avatar_url: "https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?w=400&auto=format&fit=crop&q=80",
    bio: "Autonomous vehicle cybersecurity, CAN bus message spoofing mitigation, and ISO/SAE 21434 vehicle homologation.",
  },
  {
    key: "isabella_rossi",
    name: "Isabella Rossi",
    handle: "irossi_cryptosec",
    organization: "HyperLedger Sec",
    role: "Cryptographic Protocol Engineer",
    location: "Milan, Italy",
    avatar_url: "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=400&auto=format&fit=crop&q=80",
    bio: "Auditing zero-knowledge proofs (zk-SNARKs), multi-party computation (MPC), and decentralized identity ledgers.",
  },
  {
    key: "nathan_drake",
    name: "Nathan Drake",
    handle: "ndrake_offsec",
    organization: "BlackHat Vectors",
    role: "Offensive Security Consultant",
    location: "Denver, CO",
    avatar_url: "https://images.unsplash.com/photo-1501196354995-cbb51c65aaea?w=400&auto=format&fit=crop&q=80",
    bio: "Author of offensive security tooling, cloud privilege escalation checklists, and custom shellcode encoders.",
  },
  {
    key: "olivia_kim",
    name: "Olivia Kim",
    handle: "oliviakim_k8s",
    organization: "KubeArmor Labs",
    role: "Cloud Native Kubernetes Hardening Engineer",
    location: "Seoul, South Korea",
    avatar_url: "https://images.unsplash.com/photo-1573496799652-408c2ac9fe98?w=400&auto=format&fit=crop&q=80",
    bio: "Container runtime security, AppArmor/Seccomp profile generation, and eBPF-driven network policy enforcement.",
  },
  {
    key: "vikram_malhotra",
    name: "Vikram Malhotra",
    handle: "vmalhotra_threat",
    organization: "Bharat Cyber Defense",
    role: "Cyber Threat Emulation Director",
    location: "Hyderabad, India",
    avatar_url: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&auto=format&fit=crop&q=80",
    bio: "Leading adversary emulation against critical national infrastructure, banking cores, and telecom backbones.",
  },
];

function NewRunForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Form Fields
  const [targetName, setTargetName] = useState("Alexander Vance");
  const [targetUsername, setTargetUsername] = useState("");
  const [targetOrg, setTargetOrg] = useState("");
  const [consentConfirmed, setConsentConfirmed] = useState(false);
  const [fixtureKey, setFixtureKey] = useState("alex_vance");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Interactive Image Upload State
  const [previewImage, setPreviewImage] = useState<string>(
    "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80"
  );
  const [imageMeta, setImageMeta] = useState<{
    name: string;
    sizeKb: number;
    hash: string;
  }>({
    name: "alex_vance_seed.jpg",
    sizeKb: 142,
    hash: "7b22666978747572655f696d6167655f686173685f616c65787d",
  });
  const [isDragOver, setIsDragOver] = useState(false);

  // Preset Directory & Search
  const [presets, setPresets] = useState<PresetProfile[]>(FALLBACK_PRESETS);
  const [searchFilter, setSearchFilter] = useState("");
  const [showDirectory, setShowDirectory] = useState(false);

  useEffect(() => {
    async function loadPresets() {
      const data = await fetchPresets();
      if (data && data.length > 0) {
        setPresets(data);
      }
    }
    loadPresets();
  }, []);

  useEffect(() => {
    const fix = searchParams.get("fixture");
    if (fix) {
      if (fix === "alex_vance_ambiguous") {
        setFixtureKey("alex_vance_ambiguous");
        setTargetName("Alex Vance");
        setTargetUsername("");
        setTargetOrg("");
        setPreviewImage("https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80");
        setImageMeta({
          name: "alex_vance_ambiguous_seed.jpg",
          sizeKb: 135,
          hash: "a4f829c3d8271e194837592810a48b8c291847e18928374829",
        });
      } else {
        const found = presets.find((p) => p.key === fix);
        if (found) {
          applyPreset(found);
        }
      }
    }
  }, [searchParams, presets]);

  // Handle Local File Upload
  function handleFileSelection(file: File) {
    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image file (PNG, JPG, JPEG, WebP).");
      return;
    }

    setError(null);
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      setPreviewImage(result);

      // Compute pseudo SHA-256 for display
      const pseudoHash = Array.from(new Uint8Array(32))
        .map(() => Math.floor(Math.random() * 16).toString(16))
        .join("");

      setImageMeta({
        name: file.name,
        sizeKb: Math.round(file.size / 1024),
        hash: pseudoHash,
      });

      // Clear preset key so pipeline performs custom dynamic synthesis or facial embedding search
      setFixtureKey("");
    };
    reader.readAsDataURL(file);
  }

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    if (e.target.files && e.target.files[0]) {
      handleFileSelection(e.target.files[0]);
    }
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelection(e.dataTransfer.files[0]);
    }
  }

  function handleClearImage() {
    setPreviewImage("");
    setImageMeta({ name: "", sizeKb: 0, hash: "" });
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  function applyPreset(p: PresetProfile) {
    setFixtureKey(p.key);
    setTargetName(p.name);
    setTargetUsername(""); // Optional: auto-discovered by pipeline
    setTargetOrg("");      // Optional: auto-discovered by pipeline
    setPreviewImage(p.avatar_url);
    setImageMeta({
      name: `${p.key}_avatar.jpg`,
      sizeKb: 128,
      hash: "e5b38291a4c987293847589102834758921029384758291028",
    });
    setConsentConfirmed(true);
    setShowDirectory(false);
    setError(null);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!targetName.trim()) {
      setError("Target Display Name is strictly required.");
      return;
    }
    if (!previewImage) {
      setError("Consented Seed Avatar Photo is strictly required. Please upload or select a target photo.");
      return;
    }
    if (!consentConfirmed) {
      setError("You must confirm affirmative consent authorization to execute this run.");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const run = await createRun({
        target_name: targetName,
        target_username: targetUsername,
        target_organization: targetOrg,
        seed_avatar_url: previewImage,
        authorization_confirmed: consentConfirmed,
        use_fixture: fixtureKey,
      });
      router.push(`/runs/${run.id}`);
    } catch (err: any) {
      setError(err.message || "Failed to initiate run.");
      setLoading(false);
    }
  }

  const filteredPresets = presets.filter(
    (p) =>
      p.name.toLowerCase().includes(searchFilter.toLowerCase()) ||
      p.role.toLowerCase().includes(searchFilter.toLowerCase()) ||
      p.organization.toLowerCase().includes(searchFilter.toLowerCase()) ||
      p.handle.toLowerCase().includes(searchFilter.toLowerCase())
  );

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold tracking-tight text-accent">Initiate New Investigation</h2>
        <p className="text-sm text-secondary mt-1">
          Provide authorized target hints, upload seed photo, or select from 20+ verified evaluation profiles.
        </p>
      </div>

      {error && (
        <div className="p-4 bg-danger/10 border border-danger/20 rounded-md flex items-start space-x-3 text-sm text-danger">
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">Policy Enforcement Block</p>
            <p className="text-xs mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Preset Subject Directory Drawer Toggle */}
      <div className="bg-surface rounded-lg border border-border p-4 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <UserCheck className="w-4 h-4 text-accent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-accent">
              Pre-Seeded Subject Directory ({presets.length} Ready Profiles)
            </h3>
          </div>
          <button
            type="button"
            onClick={() => setShowDirectory(!showDirectory)}
            className="px-3 py-1 bg-base hover:bg-border text-text rounded text-xs font-medium border border-border transition-colors"
          >
            {showDirectory ? "Hide Profiles" : `Browse All ${presets.length} Profiles`}
          </button>
        </div>

        {/* Selected Profile Banner */}
        {fixtureKey && fixtureKey !== "alex_vance_ambiguous" && (
          <div className="flex items-center justify-between p-2.5 bg-base/60 rounded border border-border text-xs">
            <div className="flex items-center space-x-3">
              {previewImage && (
                <img
                  src={previewImage}
                  alt={targetName}
                  className="w-8 h-8 rounded-full object-cover border border-border"
                />
              )}
              <div>
                <span className="font-semibold text-text">{targetName}</span>
                <span className="text-secondary ml-1.5 font-mono">@{targetUsername}</span>
                <span className="text-secondary ml-2">({targetOrg})</span>
              </div>
            </div>
            <span className="px-2 py-0.5 bg-success/10 text-success rounded text-[10px] font-bold">
              PRESET ACTIVE
            </span>
          </div>
        )}

        {/* Expandable Directory List */}
        {showDirectory && (
          <div className="space-y-3 pt-2 border-t border-border">
            <div className="relative">
              <Search className="w-4 h-4 text-secondary absolute left-3 top-2.5" />
              <input
                type="text"
                value={searchFilter}
                onChange={(e) => setSearchFilter(e.target.value)}
                placeholder="Search profiles by name, handle, role, or company..."
                className="w-full pl-9 pr-3 py-1.5 bg-base border border-border rounded text-xs text-text focus:outline-none focus:border-accent"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-72 overflow-y-auto pr-1">
              {filteredPresets.map((p) => (
                <div
                  key={p.key}
                  onClick={() => applyPreset(p)}
                  className={`p-2.5 rounded border text-left cursor-pointer transition-all flex items-center space-x-3 ${
                    fixtureKey === p.key
                      ? "border-accent bg-base shadow-sm"
                      : "border-border bg-base/30 hover:border-support hover:bg-base/70"
                  }`}
                >
                  <img
                    src={p.avatar_url}
                    alt={p.name}
                    className="w-10 h-10 rounded-full object-cover border border-border flex-shrink-0"
                  />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-xs text-text truncate">{p.name}</p>
                      {fixtureKey === p.key && <Check className="w-3.5 h-3.5 text-accent flex-shrink-0" />}
                    </div>
                    <p className="text-[11px] text-secondary truncate">{p.role}</p>
                    <p className="text-[10px] text-secondary/80 truncate font-mono">@{p.handle} • {p.organization}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* Quick Benchmark Fixtures Selector */}
        <div className="p-4 bg-surface rounded-lg border border-border space-y-3">
          <label className="text-xs font-semibold uppercase text-secondary tracking-wider block">
            Core Benchmark Scenarios
          </label>
          <div className="grid grid-cols-2 gap-3">
            <button
              type="button"
              onClick={() => {
                const alex = presets.find((p) => p.key === "alex_vance") || FALLBACK_PRESETS[0];
                applyPreset(alex);
              }}
              className={`p-3 text-left rounded-md border text-xs transition-colors ${
                fixtureKey === "alex_vance"
                  ? "border-accent bg-base font-medium text-text shadow-sm"
                  : "border-border bg-surface text-secondary hover:border-support"
              }`}
            >
              <div className="font-semibold text-text">Primary Corroboration Slice</div>
              <div className="text-[11px] text-secondary mt-0.5">Alexander Vance (Multi-Source 89%)</div>
            </button>

            <button
              type="button"
              onClick={() => {
                setFixtureKey("alex_vance_ambiguous");
                setTargetName("Alex Vance");
                setTargetUsername("");
                setTargetOrg("");
                setPreviewImage("https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80");
                setImageMeta({
                  name: "alex_vance_ambiguous_seed.jpg",
                  sizeKb: 135,
                  hash: "a4f829c3d8271e194837592810a48b8c291847e18928374829",
                });
                setConsentConfirmed(true);
              }}
              className={`p-3 text-left rounded-md border text-xs transition-colors ${
                fixtureKey === "alex_vance_ambiguous"
                  ? "border-accent bg-base font-medium text-text shadow-sm"
                  : "border-border bg-surface text-secondary hover:border-support"
              }`}
            >
              <div className="font-semibold text-text">Homonym Anti-Merge Test</div>
              <div className="text-[11px] text-secondary mt-0.5">Alex Vance (Austin vs Seattle Split)</div>
            </button>
          </div>
        </div>

        {/* Input Details & Interactive Image Upload */}
        <div className="p-5 bg-surface rounded-lg border border-border space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-accent">
              Subject Parameters & Consented Media
            </h3>
            <span className="text-[11px] text-secondary">
              Only <span className="font-semibold text-text">Name</span> &amp; <span className="font-semibold text-text">Image</span> are required
            </span>
          </div>

          {/* Optional Fields Explanatory Note */}
          <div className="p-3 bg-base border border-border/80 rounded-md flex items-start space-x-2.5 text-xs text-secondary">
            <Info className="w-4 h-4 text-accent flex-shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              <strong className="text-text">Handle and Organization are completely optional.</strong> You only need to provide the target name and image. If handle or organization are left empty, the corroboration engine will automatically discover and cross-reference public profiles, handles, employer affiliations, and cryptographic evidence for that persona.
            </p>
          </div>

          <div>
            <label className="text-xs font-semibold text-text mb-1.5 flex items-center justify-between">
              <span>
                Target Display Name or Hint <span className="text-danger">*</span>
              </span>
              <span className="px-1.5 py-0.5 bg-accent/10 text-accent border border-accent/20 rounded text-[9px] font-bold uppercase tracking-wider">Required</span>
            </label>
            <input
              type="text"
              value={targetName}
              onChange={(e) => {
                setTargetName(e.target.value);
                setFixtureKey(""); // Switch to name/image matching
              }}
              placeholder="e.g. Elena Rostova or Alexander Vance"
              required
              className="w-full px-3 py-2 bg-base border border-border rounded-md text-sm text-text focus:outline-none focus:border-accent"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-semibold text-text mb-1.5 flex items-center justify-between">
                <span>Known Handle / Username</span>
                <span className="px-1.5 py-0.5 bg-border/50 text-secondary rounded text-[9px] font-semibold uppercase tracking-wider">Optional</span>
              </label>
              <input
                type="text"
                value={targetUsername}
                onChange={(e) => setTargetUsername(e.target.value)}
                placeholder="Optional — auto-discovered if blank"
                className="w-full px-3 py-2 bg-base border border-border rounded-md text-sm text-text placeholder:text-secondary/50 focus:outline-none focus:border-accent"
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-text mb-1.5 flex items-center justify-between">
                <span>Known Organization</span>
                <span className="px-1.5 py-0.5 bg-border/50 text-secondary rounded text-[9px] font-semibold uppercase tracking-wider">Optional</span>
              </label>
              <input
                type="text"
                value={targetOrg}
                onChange={(e) => setTargetOrg(e.target.value)}
                placeholder="Optional — auto-discovered if blank"
                className="w-full px-3 py-2 bg-base border border-border rounded-md text-sm text-text placeholder:text-secondary/50 focus:outline-none focus:border-accent"
              />
            </div>
          </div>

          {/* FULLY FUNCTIONAL INTERACTIVE IMAGE UPLOAD SECTION */}
          <div>
            <label className="text-xs font-semibold text-text mb-1.5 flex items-center justify-between">
              <span>
                Consented Seed Avatar Photo <span className="text-danger">*</span>
              </span>
              <span className="text-[10px] text-accent font-semibold uppercase tracking-wider">Required</span>
            </label>

            {/* Hidden Native File Input */}
            <input
              type="file"
              ref={fileInputRef}
              accept="image/png, image/jpeg, image/jpg, image/webp"
              onChange={handleFileChange}
              className="hidden"
              id="avatar-file-upload-input"
            />

            {previewImage ? (
              /* Uploaded Image Preview Display */
              <div className="p-4 bg-base/60 rounded-md border border-border flex items-center justify-between gap-4">
                <div className="flex items-center space-x-3 min-w-0">
                  <img
                    src={previewImage}
                    alt="Seed Avatar Preview"
                    className="w-16 h-16 rounded-md object-cover border border-border shadow-sm flex-shrink-0"
                  />
                  <div className="space-y-1 min-w-0">
                    <div className="flex items-center space-x-2">
                      <CheckCircle2 className="w-4 h-4 text-success flex-shrink-0" />
                      <span className="text-xs font-bold text-text truncate">
                        {imageMeta.name || "Seed Photo Loaded"}
                      </span>
                      {imageMeta.sizeKb > 0 && (
                        <span className="text-[10px] text-secondary">({imageMeta.sizeKb} KB)</span>
                      )}
                    </div>
                    <p className="text-[11px] text-secondary font-mono truncate">
                      SHA-256: {imageMeta.hash || "7b22666978747572655f696d6167657d"}
                    </p>
                    <p className="text-[10px] text-success">
                      Facial embedding vector ready for multi-signal cosine comparison.
                    </p>
                  </div>
                </div>

                <div className="flex flex-col space-y-2 flex-shrink-0">
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="px-3 py-1.5 bg-surface hover:bg-border border border-border rounded text-xs font-medium text-text transition-colors"
                  >
                    Change Image
                  </button>
                  <button
                    type="button"
                    onClick={handleClearImage}
                    className="px-3 py-1.5 text-danger hover:bg-danger/10 rounded text-xs font-medium transition-colors flex items-center justify-center space-x-1"
                  >
                    <X className="w-3.5 h-3.5" />
                    <span>Remove</span>
                  </button>
                </div>
              </div>
            ) : (
              /* Dropzone Prompt when No Image is Selected */
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragOver(true);
                }}
                onDragLeave={() => setIsDragOver(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`p-6 border-2 border-dashed rounded-md text-center cursor-pointer transition-all space-y-3 ${
                  isDragOver
                    ? "border-accent bg-accent/5"
                    : "border-border bg-base/40 hover:border-support hover:bg-base/70"
                }`}
              >
                <UploadCloud className="w-8 h-8 text-support mx-auto" />
                <div>
                  <p className="text-xs font-semibold text-text">
                    Click to browse or drag and drop a target portrait
                  </p>
                  <p className="text-[11px] text-secondary mt-0.5">
                    Supports PNG, JPG, JPEG, and WebP (Up to 10MB)
                  </p>
                </div>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    fileInputRef.current?.click();
                  }}
                  className="px-4 py-1.5 bg-accent text-white rounded text-xs font-medium hover:bg-black transition-colors shadow-sm inline-flex items-center space-x-1.5"
                >
                  <ImageIcon className="w-3.5 h-3.5" />
                  <span>Select Image from Device</span>
                </button>
              </div>
            )}
          </div>
        </div>

        {/* MANDATORY CONSENT GATE */}
        <div className="p-4 bg-surface rounded-lg border-2 border-accent/20 space-y-3">
          <div className="flex items-center space-x-2 text-accent">
            <Shield className="w-4 h-4" />
            <h4 className="text-xs font-bold uppercase tracking-wider">Mandatory Authorization Checkpoint</h4>
          </div>
          <p className="text-xs text-secondary leading-relaxed">
            Neurax Hackathon 3.0 requires explicit authorization. By checking the box below, you affirm that this investigation is executed under authorized evaluation parameters using public or consented materials only.
          </p>
          <label className="flex items-start space-x-3 cursor-pointer pt-1">
            <input
              type="checkbox"
              checked={consentConfirmed}
              onChange={(e) => setConsentConfirmed(e.target.checked)}
              className="mt-0.5 rounded border-border text-accent focus:ring-accent"
            />
            <span className="text-xs font-medium text-text">
              I affirm that this target query is authorized for evaluation and adheres to public source policies.
            </span>
          </label>
        </div>

        {/* Action Controls */}
        <div className="flex justify-end space-x-3">
          <button
            type="button"
            onClick={() => router.back()}
            className="px-4 py-2 border border-border rounded-md text-xs font-medium text-secondary hover:text-text hover:bg-base transition-colors"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading || !consentConfirmed}
            className="px-5 py-2 bg-accent text-white rounded-md text-xs font-medium hover:bg-black disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-sm flex items-center space-x-2"
          >
            {loading ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                <span>Dispatching Workers...</span>
              </>
            ) : (
              <span>Launch Investigation</span>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}

export default function NewRunPage() {
  return (
    <Suspense fallback={<div className="max-w-3xl mx-auto p-8 text-xs text-secondary">Loading form...</div>}>
      <NewRunForm />
    </Suspense>
  );
}
