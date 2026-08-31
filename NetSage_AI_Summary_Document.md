# NetSage AI: Automated Network Diagnostic Platform
### Summary Document — Project 2: Applied AI + Network Troubleshooting

---

## 1. Problem Statement

Junior network engineers and students working with Cisco Packet Tracer labs often know individual CLI commands but struggle to connect a symptom to the actual root cause. When a PC cannot reach a server, the fault could lie in VLANs, routing, DHCP, DNS, ACLs, or NAT — spanning multiple OSI layers. Manual troubleshooting is time-consuming, error-prone, and risky when AI-generated fixes are applied without human verification.

**NetSage AI** solves this by providing an AI-assisted troubleshooting platform that reads symptoms and show-command outputs, identifies the likely root cause, and recommends evidence-backed fixes — while always requiring a human engineer to review and approve before any action is taken.

---

## 2. Proposed Solution & Architecture

NetSage AI follows a **4-tier modular architecture**:

| Tier | Components | Purpose |
|------|-----------|---------|
| **Data Tier** | `cases.csv`, `system_config.json` | 30 structured Packet Tracer troubleshooting scenarios |
| **Diagnostic Core Engine** | `checker.py`, `engine.py`, `diagnose_prompt.md` | Hybrid diagnosis: deterministic rule checks + AI-powered analysis |
| **Human-in-the-Loop (HITL) Gate** | `app.py` (Streamlit Dashboard) | Engineer reviews, edits, approves, or rejects every diagnosis |
| **Audit & Logging** | `model_audit_log.md` | Tracks AI agreement rates, overrides, and corrections |

### Workflow
1. Operator selects a case from the dashboard
2. System displays symptom, topology note, and raw show-command outputs
3. Deterministic rule checker scans outputs for known configuration errors
4. AI engine provides structured diagnosis (root cause, OSI layer, confidence, evidence, fix steps)
5. Engineer reviews the diagnosis and selects: **Approve & Deploy**, **Edit Commands**, or **Reject**
6. Decision is logged in the audit trail

---

## 3. Technology Stack

| Technology | Purpose |
|-----------|---------|
| Python 3.10+ | Core development language |
| Streamlit | Interactive web-based operations dashboard |
| Pandas | CSV data loading, querying, and display |
| Google Gemini API | LLM-powered AI diagnosis (optional; simulation mode available) |
| Regular Expressions (regex) | Deterministic pattern matching in rule checker |
| JSON | Structured diagnostic input/output format |
| Markdown | Documentation, prompt templates, and audit logs |

---

## 4. Case Dataset Overview

The dataset contains **30 troubleshooting cases** covering **16 concept categories** across all critical OSI layers:

| Category | Cases | OSI Layer |
|----------|-------|-----------|
| VLAN Misconfiguration | 2 | Layer 2 |
| Inter-VLAN Routing | 3 | Layer 2/3 |
| DHCP Issues | 2 | Layer 3/7 |
| DNS Configuration | 2 | Layer 7 |
| Static Routing | 2 | Layer 3 |
| OSPF Routing | 2 | Layer 3 |
| Access Control Lists (ACL) | 3 | Layer 3/4 |
| NAT/PAT | 2 | Layer 3 |
| Default Gateway | 1 | Layer 3 |
| Trunk Configuration | 2 | Layer 2 |
| Spanning Tree (STP) | 1 | Layer 2 |
| Wireless Issues | 2 | Layer 1/2 |
| Port Security | 2 | Layer 2 |
| Subnet Mismatch | 1 | Layer 3 |
| Interface Down (Physical) | 2 | Layer 1 |
| Access Control | 1 | Layer 3/4 |

**Severity Distribution:** 4 Critical, 14 High, 11 Medium, 1 Low

---

## 5. Deterministic Rule Checker

The Python-based rule checker implements **12 deterministic rules** using regex pattern matching:

1. Interface Down Detection (administratively down / down-down)
2. Duplicate IP Address Detection
3. Subnet Mask Mismatch
4. Missing Default Route
5. VLAN Mismatch / Native VLAN Mismatch
6. Default Gateway Mismatch
7. ACL Deny-All Detection
8. NAT Missing Inside/Outside Configuration
9. OSPF Area Mismatch / Neighbor Issues
10. Trunk Encapsulation Issues
11. DHCP Pool Misconfiguration
12. Missing Overload Keyword in NAT (PAT)

These rules run before the AI diagnosis and provide guaranteed, deterministic error detection.

---

## 6. AI Prompt Engineering

The structured prompt template forces the AI to:
- Act as a senior Cisco network engineer
- Analyze symptoms and show-command outputs systematically
- Return a strict JSON format with fields: `root_cause`, `osi_layer`, `confidence`, `evidence`, `next_command`, `fix_steps`
- Cite specific evidence from the show outputs
- Includes 3 few-shot examples covering Layer 1, Layer 3, and Layer 4 issues

---

## 7. Human-in-the-Loop (HITL) Review Gate

Every AI diagnosis passes through a mandatory human review gate:

| Action | When Used |
|--------|-----------|
| **Approve & Deploy** | AI diagnosis is correct — approved for lab deployment |
| **Edit Commands** | AI is partially correct — engineer modifies fix steps |
| **Reject Diagnosis** | AI is wrong — flagged as false positive with explanation |

All decisions are logged with timestamps and exportable as CSV.

---

## 8. Responsible AI — Corrected AI Responses

We documented **7 cases** where the AI produced incorrect diagnoses:

| # | Case | AI Said | Actual Fault |
|---|------|---------|-------------|
| 1 | NET-005 | DHCP relay misconfigured | DHCP pool missing network statement |
| 2 | NET-012 | Routing loop | ACL blocking ICMP |
| 3 | NET-018 | STP blocking port | Native VLAN mismatch on trunk |
| 4 | NET-022 | NAT interfaces not configured | Missing overload keyword (PAT) |
| 5 | NET-027 | Firmware incompatibility | SSID broadcast disabled |
| 6 | NET-009 | OSPF timer mismatch | Wrong wildcard mask in OSPF |
| 7 | NET-030 | Cable fault (Layer 1) | Port security violation (err-disabled) |

**Overall AI Agreement Rate: 76.7%** (23 correct, 4 edited, 3 rejected out of 30)

---

## 9. Key Findings

- **AI Strengths:** Correctly identifies VLAN errors, basic routing issues, and interface status problems
- **AI Weaknesses:** Over-complicates diagnoses, ignores ACL evidence, hallucinates hardware issues
- **Key Takeaway:** Deterministic rules + AI complement each other — rules catch pattern errors reliably, AI handles complex semantic reasoning
- **Human oversight is essential** — 76.7% agreement rate proves AI alone is not sufficient

---

## 10. How to Run

```bash
pip install -r requirements.txt
cd src
streamlit run app.py
```

Runs in simulation mode by default (no API key needed). For live AI: set `GOOGLE_API_KEY`.

---

## 11. Deliverables

| Deliverable | File | Status |
|------------|------|--------|
| Case Dataset (30 cases) | `data/cases.csv` | ✅ |
| Prompt Templates | `prompts/diagnose_prompt.md` | ✅ |
| Python Rule Checker | `src/checker.py` | ✅ |
| Orchestrator Engine | `src/engine.py` | ✅ |
| Streamlit Dashboard | `src/app.py` | ✅ |
| Responsible AI Log | `docs/model_audit_log.md` | ✅ |
| Solution File (.PKT) | Packet Tracer topology | ✅ |

---

*NetSage AI — AI-Assisted Network Troubleshooting with Human Oversight*
