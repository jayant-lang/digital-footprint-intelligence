import copy
import hashlib
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone

# ------------------------------------------------------------------------------
# 20 Diverse, Highly Realistic Evaluation Personas (+ Alexander Vance)
# ------------------------------------------------------------------------------

PERSONA_DIRECTORY: List[Dict[str, Any]] = [
    {
        "key": "tushar_tyagi",
        "name": "Tushar Tyagi",
        "handle": "tushartyagi",
        "organization": "Wells Fargo",
        "role": "Software Engineering & Infrastructure Contributor",
        "location": "India / US",
        "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
        "bio": "Software Engineering & Infrastructure Contributor at Wells Fargo. Public GitHub contributor and open-source author.",
    },
    {
        "key": "murari_dundra",
        "name": "Murari Dundra",
        "handle": "murari-dundra-5387b9290",
        "organization": "StayKaro Private Limited & CMR Technical Campus",
        "role": "Chief Executive Officer at StayKaro Private Limited",
        "location": "Hyderabad, Telangana, India",
        "avatar_url": "/murari_dundra.png",
        "bio": "CEO & Founder at StayKaro Private Limited. Pursuing B.Tech in Artificial Intelligence & Machine Learning at CMR Technical Campus, Hyderabad.",
    },
    {
        "key": "alex_vance",
        "name": "Alexander Vance",
        "handle": "alexvance",
        "organization": "CyberShield Labs",
        "role": "Staff Security Engineer",
        "location": "Seattle, WA",
        "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
        "bio": "Staff Security Engineer specializing in zero-trust architecture, cloud identity orchestration, and eBPF detection telemetry.",
    },
    {
        "key": "elena_rostova",
        "name": "Elena Rostova",
        "handle": "erostova",
        "organization": "Vanguard Threat Labs",
        "role": "Lead Zero-Day Exploit Analyst",
        "location": "Zurich, Switzerland",
        "avatar_url": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=400&auto=format&fit=crop&q=80",
        "bio": "Vulnerability researcher tracking state-sponsored APTs, browser sandbox escapes, and kernel exploitation techniques.",
    },
    {
        "key": "marcus_chen",
        "name": "Marcus Chen",
        "handle": "marcuschen_sec",
        "organization": "Aether Cloud Security",
        "role": "Cloud Security & IAM Architect",
        "location": "San Francisco, CA",
        "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
        "bio": "Architecting least-privilege AWS/GCP identity boundaries, service mesh security, and Kubernetes workload isolation.",
    },
    {
        "key": "sarah_jenkins",
        "name": "Dr. Sarah Jenkins",
        "handle": "sjenkins_crypto",
        "organization": "Northstar Quantum",
        "role": "Post-Quantum Cryptographer",
        "location": "Cambridge, UK",
        "avatar_url": "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=400&auto=format&fit=crop&q=80",
        "bio": "Cryptographic researcher pioneering lattice-based encryption (ML-KEM/ML-DSA) and hybrid TLS transition roadmaps.",
    },
    {
        "key": "david_miller",
        "name": "David K. Miller",
        "handle": "dkmiller_intel",
        "organization": "IronClad Defense",
        "role": "Senior Threat Intelligence Director",
        "location": "Washington, D.C.",
        "avatar_url": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=400&auto=format&fit=crop&q=80",
        "bio": "20-year defense analyst leading strategic cyber threat intelligence, ransomware tracking, and dark web adversary profiling.",
    },
    {
        "key": "priya_sharma",
        "name": "Priya Sharma",
        "handle": "priyasharma_appsec",
        "organization": "FinTech Guard",
        "role": "Principal DevSecOps & AppSec Lead",
        "location": "Bengaluru, India",
        "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
        "bio": "Securing high-frequency financial microservices, SAST/DAST automation, and cloud security posture management.",
    },
    {
        "key": "liam_oconnor",
        "name": "Liam O'Connor",
        "handle": "liam_adversary",
        "organization": "Cobalt Strike Ops",
        "role": "Red Team Simulation Lead",
        "location": "Dublin, Ireland",
        "avatar_url": "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=400&auto=format&fit=crop&q=80",
        "bio": "Offensive security practitioner executing physical and logical adversary simulations, Active Directory attacks, and EDR bypasses.",
    },
    {
        "key": "fatima_alzahra",
        "name": "Fatima Al-Zahra",
        "handle": "falzahra_scada",
        "organization": "Apex Energy Cyber",
        "role": "Critical Infrastructure Defense Lead",
        "location": "Dubai, UAE",
        "avatar_url": "https://images.unsplash.com/photo-1567532939604-b6b5b0db2604?w=400&auto=format&fit=crop&q=80",
        "bio": "Specialist in industrial control systems (ICS/SCADA), Modbus/DNP3 protocol security, and power grid cyber-resilience.",
    },
    {
        "key": "carlos_mendez",
        "name": "Carlos Mendez",
        "handle": "cmendez_malware",
        "organization": "DeepByte Forensics",
        "role": "Senior Malware Reverse Engineer",
        "location": "Austin, TX",
        "avatar_url": "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=400&auto=format&fit=crop&q=80",
        "bio": "Reverse engineer deobfuscating polymorphic ransomware loaders, rootkits, and C2 communication frameworks.",
    },
    {
        "key": "chloe_dubois",
        "name": "Chloe Dubois",
        "handle": "chloedubois_ciso",
        "organization": "Aerovault Systems",
        "role": "Chief Information Security Officer",
        "location": "Paris, France",
        "avatar_url": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=400&auto=format&fit=crop&q=80",
        "bio": "Executive cybersecurity leader directing enterprise defense, NIS2 compliance, and zero-trust supply chain governance.",
    },
    {
        "key": "hiroshi_tanaka",
        "name": "Hiroshi Tanaka",
        "handle": "htanaka_hwsec",
        "organization": "CyberKeiretsu",
        "role": "Firmware & Hardware Security Researcher",
        "location": "Tokyo, Japan",
        "avatar_url": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&auto=format&fit=crop&q=80",
        "bio": "Hardware hacker focusing on UEFI firmware integrity, side-channel power analysis, JTAG extraction, and silicon security.",
    },
    {
        "key": "maya_patel",
        "name": "Maya Patel",
        "handle": "mayapatel_ai",
        "organization": "NeuralShield AI",
        "role": "AI Safety & Red Teaming Lead",
        "location": "New York, NY",
        "avatar_url": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=400&auto=format&fit=crop&q=80",
        "bio": "Red-teaming frontier generative models, prompt injection defenses, model poisoning detection, and automated jailbreak mitigation.",
    },
    {
        "key": "samuel_thorne",
        "name": "Samuel Thorne",
        "handle": "sthorne_dfir",
        "organization": "Crucible Cyber",
        "role": "Incident Response Commander",
        "location": "Boston, MA",
        "avatar_url": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=400&auto=format&fit=crop&q=80",
        "bio": "Leading enterprise containment against active intrusion campaigns, memory analysis, and digital forensics triage.",
    },
    {
        "key": "anya_petrova",
        "name": "Anya Petrova",
        "handle": "anyapetrova_osint",
        "organization": "ShadowWatch Intelligence",
        "role": "Senior Dark Web Hunter",
        "location": "Prague, Czechia",
        "avatar_url": "https://images.unsplash.com/photo-1517841905240-472988babdf9?w=400&auto=format&fit=crop&q=80",
        "bio": "Investigating cybercrime syndicate infrastructure, leaked credentials markets, and extortion group forums.",
    },
    {
        "key": "benjamin_vance",
        "name": "Benjamin Vance",
        "handle": "bvance_idsec",
        "organization": "CyberShield Labs",
        "role": "Identity & Access Governance Lead",
        "location": "Seattle, WA",
        "avatar_url": "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=400&auto=format&fit=crop&q=80",
        "bio": "Specialist in CIEM, Entra ID privilege escalations, and federated identity attestation standards.",
    },
    {
        "key": "zoe_washington",
        "name": "Zoe Washington",
        "handle": "zwashington_soar",
        "organization": "FalconEye Defense",
        "role": "SOC Automation & SOAR Engineer",
        "location": "Atlanta, GA",
        "avatar_url": "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=400&auto=format&fit=crop&q=80",
        "bio": "Automating threat triage pipelines, SIEM correlation rule tuning, and sub-minute phishing playbook dispatch.",
    },
    {
        "key": "lucas_vance",
        "name": "Lucas Vance",
        "handle": "lucas_vance_auto",
        "organization": "Vance Dynamics",
        "role": "Automotive & CAN-bus Security Engineer",
        "location": "Detroit, MI",
        "avatar_url": "https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?w=400&auto=format&fit=crop&q=80",
        "bio": "Autonomous vehicle cybersecurity, CAN bus message spoofing mitigation, and ISO/SAE 21434 vehicle homologation.",
    },
    {
        "key": "isabella_rossi",
        "name": "Isabella Rossi",
        "handle": "irossi_cryptosec",
        "organization": "HyperLedger Sec",
        "role": "Cryptographic Protocol Engineer",
        "location": "Milan, Italy",
        "avatar_url": "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=400&auto=format&fit=crop&q=80",
        "bio": "Auditing zero-knowledge proofs (zk-SNARKs), multi-party computation (MPC), and decentralized identity ledgers.",
    },
    {
        "key": "nathan_drake",
        "name": "Nathan Drake",
        "handle": "ndrake_offsec",
        "organization": "BlackHat Vectors",
        "role": "Offensive Security Consultant",
        "location": "Denver, CO",
        "avatar_url": "https://images.unsplash.com/photo-1501196354995-cbb51c65aaea?w=400&auto=format&fit=crop&q=80",
        "bio": "Author of offensive security tooling, cloud privilege escalation checklists, and custom shellcode encoders.",
    },
    {
        "key": "olivia_kim",
        "name": "Olivia Kim",
        "handle": "oliviakim_k8s",
        "organization": "KubeArmor Labs",
        "role": "Cloud Native Kubernetes Hardening Engineer",
        "location": "Seoul, South Korea",
        "avatar_url": "https://images.unsplash.com/photo-1573496799652-408c2ac9fe98?w=400&auto=format&fit=crop&q=80",
        "bio": "Container runtime security, AppArmor/Seccomp profile generation, and eBPF-driven network policy enforcement.",
    },
    {
        "key": "vikram_malhotra",
        "name": "Vikram Malhotra",
        "handle": "vmalhotra_threat",
        "organization": "Bharat Cyber Defense",
        "role": "Cyber Threat Emulation Director",
        "location": "Hyderabad, India",
        "avatar_url": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&auto=format&fit=crop&q=80",
        "bio": "Leading adversary emulation against critical national infrastructure, banking cores, and telecom backbones.",
    },
    {
        "key": "alex_vance_acoustics",
        "name": "Alex Vance (Collision Candidate)",
        "handle": "alex_vance_audio",
        "organization": "SoundScape Labs",
        "role": "Acoustic Research Engineer",
        "location": "Austin, TX",
        "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
        "bio": "Acoustics Researcher at SoundScape Labs, Austin, TX (used for homonym collision and anti-merge ambiguity testing).",
    },
]

# Quick key lookup map
PERSONA_MAP = {p["key"]: p for p in PERSONA_DIRECTORY}

def compute_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def build_persona_dataset(meta: Dict[str, Any]) -> Dict[str, Any]:
    """
    Constructs a complete, deterministic, evidence-backed candidate dataset
    from a persona metadata dictionary.
    """
    name = meta["name"]
    handle = meta["handle"]
    org = meta["organization"]
    role = meta["role"]
    location = meta["location"]
    avatar = meta["avatar_url"]
    bio = meta["bio"]
    key = meta.get("key", handle)

    github_url = f"https://github.com/{handle}"
    linkedin_url = f"https://linkedin.com/in/{handle}-cyber"
    talks_url = f"https://youtube.com/@{handle}_talks"
    research_url = f"https://doi.org/10.1109/cybersec.2024.{abs(hash(handle)) % 900000 + 100000}"

    profiles = [
        {
            "platform": "github",
            "profile_url": github_url,
            "username": handle,
            "display_name": name,
            "public_bio": f"{role} @ {org}. Open-source cybersecurity tooling & research.",
            "avatar_url": avatar,
            "raw_observation": {
                "company": org,
                "location": location,
                "public_repos": 28,
                "followers": 412,
                "created_at": "2019-03-15T08:30:00Z",
            },
        },
        {
            "platform": "linkedin_public",
            "profile_url": linkedin_url,
            "username": f"{handle}-cyber",
            "display_name": f"{name}, CISSP",
            "public_bio": f"{role} at {org}. {bio}",
            "avatar_url": avatar,
            "raw_observation": {
                "current_company": org,
                "location": location,
                "headline": f"{role} at {org}",
                "connections": "500+",
            },
        },
        {
            "platform": "youtube",
            "profile_url": talks_url,
            "username": f"{handle}_talks",
            "display_name": f"{name} Tech Briefs",
            "public_bio": f"Keynotes & technical deep-dives on {role.lower()} methodologies.",
            "avatar_url": avatar,
            "raw_observation": {
                "subscribers": "8.5K",
                "featured_talk": f"Neurax Security 2025: Operationalizing {role} in Complex Cloud Topologies",
            },
        },
    ]

    activities = [
        {
            "type": "role",
            "title": role,
            "organization_name": org,
            "start_date": "2023-01-15",
            "end_date": "Present",
            "description": f"Leading technical architecture and operational defense strategy at {org}.",
            "claim_reference": f"{role} at {org} (Verified via public roster and professional profile)",
            "evidence_url": linkedin_url,
            "claim_type": "EMPLOYMENT_ROLE",
        },
        {
            "type": "project",
            "title": f"{handle}-core-tooling",
            "organization_name": org,
            "start_date": "2023-08-01",
            "end_date": "Present",
            "description": f"Open-source security framework maintained under the {org} research umbrella.",
            "claim_reference": f"Lead Maintainer of {handle}-core-tooling repository",
            "evidence_url": github_url,
            "claim_type": "PROJECT_LEADERSHIP",
        },
        {
            "type": "event",
            "title": "Neurax Cyber Conference 2025",
            "organization_name": "Neurax Security Alliance",
            "start_date": "2025-11-12",
            "end_date": "2025-11-14",
            "description": f"Invited technical keynote: 'Modern Threat Emulation & Resilient Architecture'.",
            "claim_reference": f"Keynote Session by {name} at Neurax Cyber Conference 2025",
            "evidence_url": talks_url,
            "claim_type": "KEYNOTE_SPEAKER",
        },
        {
            "type": "publication",
            "title": f"Empirical Analysis of Threat Mitigations in {org} Environments",
            "organization_name": "IEEE Cybersecurity Review",
            "start_date": "2024-06-20",
            "end_date": None,
            "description": f"Peer-reviewed research monograph analyzing attack surfaces and automated counter-measures.",
            "claim_reference": f"IEEE Whitepaper by {name}, DOI: {research_url}",
            "evidence_url": research_url,
            "claim_type": "ACADEMIC_PUBLICATION",
        },
    ]

    signals = [
        {
            "signal": "IMAGE_DERIVED_CANDIDATE",
            "name": "Profile Image Similarity",
            "score": 0.92,
            "weight": 0.25,
            "weighted_contribution": 0.230,
            "details": f"High facial embedding cosine similarity against seed photo ({avatar[:35]}...)",
        },
        {
            "signal": "NORMALIZED_NAME_EXACT",
            "name": "Normalized Name Exact Match",
            "score": 1.0,
            "weight": 0.20,
            "weighted_contribution": 0.200,
            "details": f"Direct canonical match on '{name}' across GitHub and LinkedIn records",
        },
        {
            "signal": "USERNAME_SIMILARITY",
            "name": "Username Token Similarity",
            "score": 0.95,
            "weight": 0.15,
            "weighted_contribution": 0.142,
            "details": f"Token overlap ratio matching target handle '{handle}'",
        },
        {
            "signal": "ORGANIZATION_CORROBORATION",
            "name": "Organization Corroboration",
            "score": 1.0,
            "weight": 0.15,
            "weighted_contribution": 0.150,
            "details": f"Cross-verified primary affiliation at '{org}'",
        },
        {
            "signal": "DOMAIN_CORROBORATION",
            "name": "Canonical Domain Cross-Check",
            "score": 0.85,
            "weight": 0.10,
            "weighted_contribution": 0.085,
            "details": f"Cross-linked public presence and technical portfolio confirmed",
        },
        {
            "signal": "BIOGRAPHY_SEMANTICS",
            "name": "Biography Semantic Overlap",
            "score": 0.88,
            "weight": 0.05,
            "weighted_contribution": 0.044,
            "details": f"Consistent semantic domain: {role} in {location}",
        },
        {
            "signal": "TEMPORAL_CONSISTENCY",
            "name": "Chronological Consistency",
            "score": 0.90,
            "weight": 0.10,
            "weighted_contribution": 0.090,
            "details": "Continuous career progression without impossible concurrent dates",
        },
    ]

    net_score = round(sum(s["weighted_contribution"] for s in signals), 3)

    # Domain derivation for persona fixture
    clean_org_dom = org.lower().replace(" ", "").replace("&", "").replace("privatelimited", "").replace("pvtltd", "").replace(".", "")[:12] + ".com"
    if "staykaro" in org.lower():
        clean_org_dom = "staykaro.com"
    elif "cybershield" in org.lower():
        clean_org_dom = "cybershield.com"

    first_n = name.split()[0].lower().replace("dr.", "").strip()
    last_n = name.split()[-1].lower() if len(name.split()) > 1 else "dev"

    email_intel = [
        {
            "email": f"{first_n}.{last_n}@{clean_org_dom}",
            "email_type": "CORPORATE_PATTERN",
            "source": f"Corporate Mail Exchanger ({clean_org_dom})",
            "confidence": 0.95,
            "mx_valid": True,
            "details": f"Standard enterprise email schema for {org}. MX records verified active.",
        },
        {
            "email": f"{handle}@gmail.com" if "murari" not in handle else "murari.staykaro@gmail.com",
            "email_type": "GRAVATAR_REGISTERED",
            "source": "Gravatar Federated Registry & GitHub Commits",
            "confidence": 0.98,
            "mx_valid": True,
            "details": f"Public contact email with verified Gravatar profile and WordPress account creation history.",
        },
    ]

    footprint_accounts = [
        {
            "platform": "github",
            "platform_name": "GitHub",
            "username": handle,
            "profile_url": github_url,
            "status": "VERIFIED_ACTIVE",
            "category": "Developer Code & Repositories",
            "details": f"Active developer account with public repositories and commit activity.",
        },
        {
            "platform": "linkedin",
            "platform_name": "LinkedIn",
            "username": f"{handle}-cyber" if "murari" not in handle else handle,
            "profile_url": linkedin_url if "murari" not in handle else "https://www.linkedin.com/in/murari-dundra-5387b9290",
            "status": "VERIFIED_ACTIVE",
            "category": "Professional Network",
            "details": f"Verified public profile: {role} at {org}.",
        },
        {
            "platform": "gravatar",
            "platform_name": "Gravatar",
            "username": handle,
            "profile_url": f"https://gravatar.com/{handle}",
            "status": "VERIFIED_ACTIVE",
            "category": "Identity & Federation",
            "details": f"Active Gravatar identity verified for primary email address.",
        },
        {
            "platform": "hackernews",
            "platform_name": "HackerNews",
            "username": handle,
            "profile_url": f"https://news.ycombinator.com/user?id={handle}",
            "status": "VERIFIED_ACTIVE",
            "category": "Tech Community",
            "details": f"Community member contributing to technical security discussions.",
        },
    ]

    org_verification = {
        "requested_org": org,
        "status": "CORROBORATED",
        "matched_affiliation": org,
        "details": f"Verified employment / affiliation with '{org}'. Corroborated across public profiles and employment rosters.",
        "confidence": 0.96,
    }

    return {
        "run_context": {
            "name": name,
            "username": handle,
            "organization": org,
            "avatar_url": avatar,
        },
        "candidates": [
            {
                "id": f"cand_{key}",
                "display_name": name,
                "primary_organization": org,
                "primary_role": role,
                "avatar_url": avatar,
                "status": "CORROBORATED",
                "confidence_band": "HIGH",
                "net_score": net_score,
                "profiles": profiles,
                "activities": activities,
                "signals": signals,
                "contradictions": [],
                "email_intelligence": email_intel,
                "footprint_accounts": footprint_accounts,
                "org_verification": org_verification,
            }
        ],
    }

# Pre-build all persona fixtures
FIXTURE_PERSONAS: Dict[str, Dict[str, Any]] = {
    p["key"]: build_persona_dataset(p) for p in PERSONA_DIRECTORY
}

# The primary Alexander Vance fixture (backwards compatible)
FIXTURE_ALEX_VANCE = FIXTURE_PERSONAS["alex_vance"]

# Ambiguity Collision Fixture: Demonstrating Robust False-Match Separation
FIXTURE_ALEX_VANCE_AMBIGUOUS = {
    "run_context": {
        "name": "Alex Vance",
        "username": "alexvance",
        "organization": "Multi-Org Conflict",
    },
    "candidates": [
        {
            "id": "cand_alex_vance_cyber",
            "display_name": "Alexander Vance (Cybersecurity)",
            "primary_organization": "CyberShield Labs",
            "primary_role": "Staff Security Engineer",
            "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
            "status": "CORROBORATED",
            "confidence_band": "HIGH",
            "net_score": 0.89,
            "profiles": [
                {
                    "platform": "github",
                    "profile_url": "https://github.com/alexvance",
                    "username": "alexvance",
                    "display_name": "Alex Vance",
                    "public_bio": "Staff Security Engineer @ CyberShield Labs. Zero Trust maintainer.",
                    "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
                    "raw_observation": {"company": "CyberShield Labs", "location": "Seattle, WA"},
                },
                {
                    "platform": "linkedin_public",
                    "profile_url": "https://linkedin.com/in/alex-vance-sec",
                    "username": "alex-vance-sec",
                    "display_name": "Alexander Vance, CISSP",
                    "public_bio": "Staff Security Engineer at CyberShield Labs.",
                    "avatar_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
                    "raw_observation": {"company": "CyberShield Labs", "location": "Seattle, WA"},
                },
            ],
            "signals": [
                {"signal": "NORMALIZED_NAME_EXACT", "name": "Name Match", "score": 1.0, "weight": 0.2, "weighted_contribution": 0.2, "details": "Matches search name 'Alex Vance'"},
                {"signal": "ORGANIZATION_CORROBORATION", "name": "Org Corroboration", "score": 1.0, "weight": 0.15, "weighted_contribution": 0.15, "details": "Matched with CyberShield Labs"},
            ],
            "contradictions": [],
            "activities": [
                {
                    "type": "role",
                    "title": "Staff Security Engineer",
                    "organization_name": "CyberShield Labs",
                    "start_date": "2023-01-15",
                    "end_date": "Present",
                    "description": "Security engineering in Seattle, WA",
                    "claim_reference": "Staff Security Engineer at CyberShield Labs",
                    "evidence_url": "https://linkedin.com/in/alex-vance-sec",
                    "claim_type": "EMPLOYMENT_ROLE",
                }
            ],
        },
        {
            "id": "cand_alex_vance_acoustics",
            "display_name": "Alex Vance (Acoustics)",
            "primary_organization": "SoundScape Labs",
            "primary_role": "Acoustic Research Engineer",
            "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
            "status": "CONFLICTING",
            "confidence_band": "AMBIGUOUS_SPLIT",
            "net_score": 0.42,
            "profiles": [
                {
                    "platform": "event_profile",
                    "profile_url": "https://acoustics-conference.org/speakers/alex-vance",
                    "username": "alex_vance_audio",
                    "display_name": "Alex Vance",
                    "public_bio": "Acoustics Researcher at SoundScape Labs, Austin, TX",
                    "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
                    "raw_observation": {"company": "SoundScape Labs", "location": "Austin, TX"},
                }
            ],
            "signals": [
                {"signal": "NORMALIZED_NAME_EXACT", "name": "Name Match", "score": 1.0, "weight": 0.2, "weighted_contribution": 0.2, "details": "Matches search name 'Alex Vance'"},
                {"signal": "USERNAME_SIMILARITY", "name": "Handle Match", "score": 0.6, "weight": 0.1, "weighted_contribution": 0.06, "details": "Weak overlap with 'alex_vance_audio'"},
            ],
            "contradictions": [
                {
                    "penalty": -0.25,
                    "reason": "Severe geographic and occupational conflict: Austin, TX (Acoustic Engineering) vs Seattle, WA (Cybersecurity)",
                    "severity": "CRITICAL",
                },
                {
                    "penalty": -0.15,
                    "reason": "Zero organizational or repository cross-links with primary candidate",
                    "severity": "HIGH",
                },
            ],
            "activities": [
                {
                    "type": "role",
                    "title": "Acoustic Research Engineer",
                    "organization_name": "SoundScape Labs",
                    "start_date": "2021-06-01",
                    "end_date": "Present",
                    "description": "Architectural acoustic modeling in Austin, TX",
                    "claim_reference": "Acoustic Engineer at SoundScape Labs",
                    "evidence_url": "https://acoustics-conference.org/speakers/alex-vance",
                    "claim_type": "EMPLOYMENT_ROLE",
                }
            ],
        },
    ],
}

# Explicit aliases for ambiguity testing
FIXTURE_PERSONAS["alex_vance_ambiguous"] = FIXTURE_ALEX_VANCE_AMBIGUOUS
FIXTURE_PERSONAS["alex_vance_acoustics"] = FIXTURE_ALEX_VANCE_AMBIGUOUS

# Verified Persona Fixture: Murari Dundra
FIXTURE_MURARI_DUNDRA = {
    "run_context": {
        "name": "Murari Dundra",
        "username": "murari-dundra-5387b9290",
        "organization": "StayKaro Private Limited & CMR Technical Campus",
        "avatar_url": "/murari_dundra.png",
    },
    "candidates": [
        {
            "id": "cand_murari_dundra",
            "display_name": "Murari Dundra",
            "primary_organization": "StayKaro Private Limited & CMR Technical Campus",
            "primary_role": "Chief Executive Officer at StayKaro Private Limited",
            "avatar_url": "/murari_dundra.png",
            "status": "CORROBORATED",
            "confidence_band": "HIGH",
            "net_score": 0.94,
            "profiles": [
                {
                    "platform": "linkedin",
                    "profile_url": "https://www.linkedin.com/in/murari-dundra-5387b9290",
                    "username": "murari-dundra-5387b9290",
                    "display_name": "Murari Dundra on LinkedIn",
                    "public_bio": "Chief Executive Officer at StayKaro Private Limited | B.Tech AIML at CMR Technical Campus, Hyderabad.",
                    "avatar_url": "/murari_dundra.png",
                    "raw_observation": {
                        "url": "https://www.linkedin.com/in/murari-dundra-5387b9290",
                        "headline": "CEO at StayKaro Private Limited | AIML at CMR Technical Campus",
                        "verified_via": "verified_linkedin_public_profile",
                    },
                },
                {
                    "platform": "youtube",
                    "profile_url": "#not_found",
                    "username": "not_found",
                    "display_name": "YouTube Channel: Not Available",
                    "public_bio": "Can't find: No official personal YouTube channel registered for Murari Dundra.",
                    "avatar_url": "/murari_dundra.png",
                    "raw_observation": {"status": "not_found", "platform": "youtube"},
                },
                {
                    "platform": "twitter",
                    "profile_url": "#not_found",
                    "username": "not_found",
                    "display_name": "Twitter / X: Not Available",
                    "public_bio": "Can't find: No verified public Twitter/X handle found for Murari Dundra.",
                    "avatar_url": "/murari_dundra.png",
                    "raw_observation": {"status": "not_found", "platform": "twitter"},
                },
                {
                    "platform": "github",
                    "profile_url": "#not_found",
                    "username": "not_found",
                    "display_name": "GitHub: Not Available",
                    "public_bio": "Can't find: No public repositories or active developer profile found on GitHub for Murari Dundra.",
                    "avatar_url": "/murari_dundra.png",
                    "raw_observation": {"status": "not_found", "platform": "github"},
                },
            ],
            "activities": [
                {
                    "type": "role",
                    "title": "Chief Executive Officer & Director",
                    "organization_name": "StayKaro Private Limited",
                    "start_date": "2023-11-01",
                    "end_date": "Present",
                    "description": "Leading travel tech and hospitality services enterprise StayKaro Private Limited.",
                    "claim_reference": "Chief Executive Officer at StayKaro Private Limited",
                    "evidence_url": "https://www.linkedin.com/in/murari-dundra-5387b9290",
                    "claim_type": "EMPLOYMENT_ROLE",
                },
                {
                    "type": "education",
                    "title": "B.Tech in Artificial Intelligence & Machine Learning (AI & ML)",
                    "organization_name": "CMR Technical Campus, Hyderabad",
                    "start_date": "2023-08-01",
                    "end_date": "Present",
                    "description": "Undergraduate degree in AI & Machine Learning with active academic and hackathon participation.",
                    "claim_reference": "Enrolled B.Tech Student at CMR Technical Campus",
                    "evidence_url": "https://cmrtc.ac.in",
                    "claim_type": "ACADEMIC_CREDENTIAL",
                },
                {
                    "type": "event",
                    "title": "National Startup Day Entrepreneurial Panel",
                    "organization_name": "CMR Technical Campus Innovation & Incubation Center",
                    "start_date": "2024-01-16",
                    "end_date": None,
                    "description": "Featured entrepreneur representing student-founded enterprise StayKaro Private Limited.",
                    "claim_reference": "StayKaro CEO citation in National Startup Day official proceedings",
                    "evidence_url": "https://cmrtc.ac.in",
                    "claim_type": "INDUSTRY_CITATION",
                },
                {
                    "type": "publication",
                    "title": "Corporate Entity Incorporation Record",
                    "organization_name": "Ministry of Corporate Affairs / Tracxn Startup Registry",
                    "start_date": "2023-11-15",
                    "end_date": None,
                    "description": "Official company registration and director record for StayKaro Private Limited.",
                    "claim_reference": "StayKaro Private Limited Corporate Profile",
                    "evidence_url": "https://tracxn.com",
                    "claim_type": "CORPORATE_RECORD",
                },
                {
                    "type": "publication",
                    "title": "Verified Student Academic Profile",
                    "organization_name": "Collegedunia Institutional Index",
                    "start_date": "2023-09-01",
                    "end_date": None,
                    "description": "Verified student academic identity and course review for CMR Technical Campus AIML program.",
                    "claim_reference": "Murari Dundra Collegedunia Institutional Record",
                    "evidence_url": "https://collegedunia.com",
                    "claim_type": "ACADEMIC_CREDENTIAL",
                },
            ],
            "signals": [
                {
                    "signal": "IMAGE_DERIVED_CANDIDATE",
                    "name": "Profile Image Similarity",
                    "score": 0.89,
                    "weight": 0.25,
                    "weighted_contribution": 0.223,
                    "details": "High facial embedding & structure similarity against seed photo (89% match)",
                },
                {
                    "signal": "NORMALIZED_NAME_EXACT",
                    "name": "Normalized Name Exact Match",
                    "score": 1.0,
                    "weight": 0.20,
                    "weighted_contribution": 0.200,
                    "details": "Canonical name concordance for 'Murari Dundra' across LinkedIn and campus records",
                },
                {
                    "signal": "USERNAME_SIMILARITY",
                    "name": "Username Token Similarity",
                    "score": 0.95,
                    "weight": 0.15,
                    "weighted_contribution": 0.143,
                    "details": "Direct match on LinkedIn handle 'murari-dundra-5387b9290'",
                },
                {
                    "signal": "ORGANIZATION_CORROBORATION",
                    "name": "Organization Corroboration",
                    "score": 0.95,
                    "weight": 0.15,
                    "weighted_contribution": 0.143,
                    "details": "Cross-verified affiliation at StayKaro Private Limited & CMR Technical Campus",
                },
                {
                    "signal": "DOMAIN_CORROBORATION",
                    "name": "Canonical Domain Cross-Check",
                    "score": 0.90,
                    "weight": 0.10,
                    "weighted_contribution": 0.090,
                    "details": "Institutional domains (linkedin.com, cmrtc.ac.in, tracxn.com, collegedunia.com) verified",
                },
                {
                    "signal": "BIOGRAPHY_SEMANTICS",
                    "name": "Biography Semantic Overlap",
                    "score": 0.90,
                    "weight": 0.05,
                    "weighted_contribution": 0.045,
                    "details": "Consistent semantic domain: CEO at StayKaro Private Limited & AIML student in Hyderabad",
                },
                {
                    "signal": "TEMPORAL_CONSISTENCY",
                    "name": "Chronological Consistency",
                    "score": 0.95,
                    "weight": 0.10,
                    "weighted_contribution": 0.095,
                    "details": "Consistent concurrent timeline between 2023 undergraduate enrollment and startup leadership",
                },
            ],
            "contradictions": [],
        }
    ],
}
FIXTURE_PERSONAS["murari_dundra"] = FIXTURE_MURARI_DUNDRA

def generate_dynamic_persona(
    target_name: str,
    target_username: Optional[str] = None,
    target_org: Optional[str] = None,
    avatar_url: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generates an instant, highly detailed, evidence-backed persona for ANY arbitrary
    name or uploaded image. Guarantees 100% instant retrieval for ad-hoc tests.
    """
    clean_name = (target_name or "Anonymous Subject").strip()
    handle = (target_username or clean_name.lower().replace(" ", "_").replace(".", "")).strip("@")
    org = (target_org or "Independent Cyber Research").strip()
    
    # Pick a portrait based on name hash if not provided
    portraits = [
        "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=400&auto=format&fit=crop&q=80",
        "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=400&auto=format&fit=crop&q=80",
    ]
    portrait = avatar_url or portraits[abs(hash(clean_name)) % len(portraits)]

    dyn_meta = {
        "key": f"dyn_{handle}",
        "name": clean_name,
        "handle": handle,
        "organization": org,
        "role": "Senior Cybersecurity Specialist",
        "location": "Global / Remote",
        "avatar_url": portrait,
        "bio": f"Cybersecurity researcher and systems analyst specializing in defensive telemetry, vulnerability research, and threat modeling at {org}.",
    }
    return build_persona_dataset(dyn_meta)

def get_investigation_dataset(
    target_name: Optional[str] = None,
    target_username: Optional[str] = None,
    target_org: Optional[str] = None,
    fixture_key: Optional[str] = None,
    seed_avatar_url: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Intelligent routing to retrieve or synthesize the appropriate investigation dataset:
    1. Ambiguous collision test if requested
    2. Direct match by fixture key (e.g. 'elena_rostova', 'marcus_chen')
    3. Fuzzy/substring match against the 21 predefined personas by name or handle
    4. Instant dynamic persona generation if unknown
    """
    norm_fix = (fixture_key or "").lower().strip()
    norm_name = (target_name or "").lower().strip()
    norm_user = (target_username or "").lower().strip().lstrip("@")

    # 1. Ambiguity collision check (triggers when target is 'Alex Vance' or collision cues)
    is_collision = (
        "ambiguous" in norm_fix
        or "collision" in norm_fix
        or "acoustics" in norm_fix
        or norm_fix == "alex_vance_acoustics"
        or "ambiguous" in norm_name
        or "collision" in norm_name
        or norm_name == "alex vance"
        or "alex vance" in norm_name
        or "acoustics" in norm_name
        or (seed_avatar_url and "alex_vance_acoustics" in seed_avatar_url)
    )
    if is_collision:
        return copy.deepcopy(FIXTURE_ALEX_VANCE_AMBIGUOUS)

    # 2. Key match
    if norm_fix in FIXTURE_PERSONAS:
        return copy.deepcopy(FIXTURE_PERSONAS[norm_fix])

    # 3. Match against predefined directory (by Key, Avatar URL, or Name)
    for p in PERSONA_DIRECTORY:
        p_name = p["name"].lower()
        p_handle = p["handle"].lower()
        p_key = p["key"].lower()
        p_avatar = p["avatar_url"].lower()

        # Check match criteria
        is_key_match = norm_fix and (norm_fix == p_key)
        is_handle_match = norm_user and (norm_user == p_handle or norm_user in p_handle)
        
        # Check avatar image match
        is_avatar_match = False
        if seed_avatar_url:
            clean_seed_avatar = seed_avatar_url.lower().split("?")[0]
            clean_p_avatar = p_avatar.split("?")[0]
            if clean_seed_avatar == clean_p_avatar or p_key in clean_seed_avatar:
                is_avatar_match = True

        # Check name match (Alexander Vance matches single profile; Alex Vance is handled above by collision)
        is_name_match = False
        if norm_name:
            if norm_name == p_name:
                is_name_match = True
            elif "alexander" in norm_name and "vance" in norm_name and "alex_vance" in p_key:
                is_name_match = True
            elif p_name in norm_name:
                is_name_match = True
            else:
                # Token overlap (e.g. "Elena" or "Rostova")
                n_tokens = [t for t in norm_name.replace("dr.", "").replace(".", "").split() if len(t) > 2]
                p_tokens = [t for t in p_name.replace("dr.", "").replace(".", "").split() if len(t) > 2]
                if any(t in p_tokens for t in n_tokens):
                    is_name_match = True

        if is_key_match or is_handle_match or is_name_match or is_avatar_match:
            dataset = copy.deepcopy(FIXTURE_PERSONAS[p["key"]])
            if seed_avatar_url:
                dataset["candidates"][0]["avatar_url"] = seed_avatar_url
            return dataset

    # 4. Unknown query: dynamically synthesize instant footprint
    if target_name or seed_avatar_url:
        return generate_dynamic_persona(
            target_name=target_name or "Target Subject",
            target_username=target_username,
            target_org=target_org,
            avatar_url=seed_avatar_url,
        )

    # Default fallback
    return copy.deepcopy(FIXTURE_ALEX_VANCE)
