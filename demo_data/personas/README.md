# 👥 Evaluation Personas & Image Dataset

This directory contains the realistic persona dataset and corresponding local avatar images used for offline evaluation, multi-platform entity correlation, and anti-merge ambiguity testing.

## Persona Image & Profile Catalog

| Avatar | Name | Role & Affiliation | Location | Handle | Local Image File |
| :---: | :--- | :--- | :--- | :--- | :--- |
| <img src="./alex_vance.jpg" width="60" height="60" /> | **Alexander Vance** | Staff Security Engineer<br>*CyberShield Labs* | Seattle, WA | `alexvance` | [`alex_vance.jpg`](./alex_vance.jpg) |
| <img src="./elena_rostova.jpg" width="60" height="60" /> | **Elena Rostova** | Lead Zero-Day Exploit Analyst<br>*Vanguard Threat Labs* | Zurich, Switzerland | `erostova` | [`elena_rostova.jpg`](./elena_rostova.jpg) |
| <img src="./marcus_chen.jpg" width="60" height="60" /> | **Marcus Chen** | Cloud Security & IAM Architect<br>*Aether Cloud Security* | San Francisco, CA | `marcuschen_sec` | [`marcus_chen.jpg`](./marcus_chen.jpg) |
| <img src="./sarah_jenkins.jpg" width="60" height="60" /> | **Dr. Sarah Jenkins** | Post-Quantum Cryptographer<br>*Northstar Quantum* | Cambridge, UK | `sjenkins_crypto` | [`sarah_jenkins.jpg`](./sarah_jenkins.jpg) |
| <img src="./david_miller.jpg" width="60" height="60" /> | **David K. Miller** | Senior Threat Intelligence Director<br>*IronClad Defense* | Washington, D.C. | `dkmiller_intel` | [`david_miller.jpg`](./david_miller.jpg) |
| <img src="./priya_sharma.jpg" width="60" height="60" /> | **Priya Sharma** | Principal DevSecOps & AppSec Lead<br>*FinTech Guard* | Bengaluru, India | `priyasharma_appsec` | [`priya_sharma.jpg`](./priya_sharma.jpg) |
| <img src="./liam_oconnor.jpg" width="60" height="60" /> | **Liam O'Connor** | Red Team Simulation Lead<br>*Cobalt Strike Ops* | Dublin, Ireland | `liam_adversary` | [`liam_oconnor.jpg`](./liam_oconnor.jpg) |
| <img src="./fatima_alzahra.jpg" width="60" height="60" /> | **Fatima Al-Zahra** | Critical Infrastructure Defense Lead<br>*Apex Energy Cyber* | Dubai, UAE | `falzahra_scada` | [`fatima_alzahra.jpg`](./fatima_alzahra.jpg) |
| <img src="./carlos_mendez.jpg" width="60" height="60" /> | **Carlos Mendez** | Senior Malware Reverse Engineer<br>*DeepByte Forensics* | Austin, TX | `cmendez_malware` | [`carlos_mendez.jpg`](./carlos_mendez.jpg) |
| <img src="./chloe_dubois.jpg" width="60" height="60" /> | **Chloe Dubois** | Chief Information Security Officer<br>*Aerovault Systems* | Paris, France | `chloedubois_ciso` | [`chloe_dubois.jpg`](./chloe_dubois.jpg) |
| <img src="./hiroshi_tanaka.jpg" width="60" height="60" /> | **Hiroshi Tanaka** | Firmware & Hardware Security Researcher<br>*CyberKeiretsu* | Tokyo, Japan | `htanaka_hwsec` | [`hiroshi_tanaka.jpg`](./hiroshi_tanaka.jpg) |
| <img src="./maya_patel.jpg" width="60" height="60" /> | **Maya Patel** | AI Safety & Red Teaming Lead<br>*NeuralShield AI* | New York, NY | `mayapatel_ai` | [`maya_patel.jpg`](./maya_patel.jpg) |
| <img src="./samuel_thorne.jpg" width="60" height="60" /> | **Samuel Thorne** | Incident Response Commander<br>*Crucible Cyber* | Boston, MA | `sthorne_dfir` | [`samuel_thorne.jpg`](./samuel_thorne.jpg) |
| <img src="./anya_petrova.jpg" width="60" height="60" /> | **Anya Petrova** | Senior Dark Web Hunter<br>*ShadowWatch Intelligence* | Prague, Czechia | `anyapetrova_osint` | [`anya_petrova.jpg`](./anya_petrova.jpg) |
| <img src="./benjamin_vance.jpg" width="60" height="60" /> | **Benjamin Vance** | Identity & Access Governance Lead<br>*CyberShield Labs* | Seattle, WA | `bvance_idsec` | [`benjamin_vance.jpg`](./benjamin_vance.jpg) |
| <img src="./zoe_washington.jpg" width="60" height="60" /> | **Zoe Washington** | SOC Automation & SOAR Engineer<br>*FalconEye Defense* | Atlanta, GA | `zwashington_soar` | [`zoe_washington.jpg`](./zoe_washington.jpg) |
| <img src="./lucas_vance.jpg" width="60" height="60" /> | **Lucas Vance** | Automotive & CAN-bus Security Engineer<br>*Vance Dynamics* | Detroit, MI | `lucas_vance_auto` | [`lucas_vance.jpg`](./lucas_vance.jpg) |
| <img src="./isabella_rossi.jpg" width="60" height="60" /> | **Isabella Rossi** | Cryptographic Protocol Engineer<br>*HyperLedger Sec* | Milan, Italy | `irossi_cryptosec` | [`isabella_rossi.jpg`](./isabella_rossi.jpg) |
| <img src="./nathan_drake.jpg" width="60" height="60" /> | **Nathan Drake** | Offensive Security Consultant<br>*BlackHat Vectors* | Denver, CO | `ndrake_offsec` | [`nathan_drake.jpg`](./nathan_drake.jpg) |
| <img src="./olivia_kim.jpg" width="60" height="60" /> | **Olivia Kim** | Cloud Native Kubernetes Hardening Engineer<br>*KubeArmor Labs* | Seoul, South Korea | `oliviakim_k8s` | [`olivia_kim.jpg`](./olivia_kim.jpg) |
| <img src="./vikram_malhotra.jpg" width="60" height="60" /> | **Vikram Malhotra** | Cyber Threat Emulation Director<br>*Bharat Cyber Defense* | Hyderabad, India | `vmalhotra_threat` | [`vikram_malhotra.jpg`](./vikram_malhotra.jpg) |
| <img src="./alex_vance_acoustics.jpg" width="60" height="60" /> | **Alex Vance (Collision Candidate)** | Acoustic Research Engineer<br>*SoundScape Labs* | Austin, TX | `alex_vance_audio` | [`alex_vance_acoustics.jpg`](./alex_vance_acoustics.jpg) |

Each persona is mapped to its deterministic dataset in `backend/app/adapters/mock_fixtures.py` and served statically by the frontend under `/images/personas/<filename>`.
