# NetSage AI — Individual Contribution Document

**Submission Type:** Individual Participant  
**Project Title:** NetSage AI — AI-Assisted Network Troubleshooting with Human-in-the-Loop Verification  
**Category:** Applied AI + Network Troubleshooting (Project 2)  
**Date:** August 2026  

---

## Declaration

I am an **individual participant** in this project. The entire solution — including all source code, documentation, testing, and design — has been developed solely by me. There are no team members; this is a solo submission.

---

## Summary of My Solution

I have developed **NetSage AI**, an AI-powered network diagnostic platform that assists junior network engineers and students in troubleshooting Cisco Packet Tracer lab environments. The solution combines deterministic rule-based analysis with AI-powered diagnosis and enforces a mandatory Human-in-the-Loop (HITL) review gate before any remediation action is applied.

### What I Built

1. **30 Network Troubleshooting Cases** — I designed and created a comprehensive dataset of 30 network troubleshooting scenarios covering 16 different network concept categories (VLANs, routing, DHCP, DNS, ACLs, NAT, wireless, port security, etc.) across all critical OSI layers (Layer 1 through Layer 7). Each case includes realistic Cisco IOS show-command outputs, symptoms, topology notes, expected faults, severity levels, and concept tags.

2. **Deterministic Rule Checker (checker.py — 182 lines)** — I implemented 12 Python-based rules using regular expressions that scan show-command outputs for known configuration errors. These rules provide guaranteed, 100% reliable detection of common issues like interface down states, duplicate IPs, missing routes, VLAN mismatches, ACL deny-all statements, NAT misconfigurations, and OSPF area mismatches.

3. **AI Diagnosis Engine (engine.py — 244 lines)** — I built the orchestrator engine that combines the rule checker with AI-powered analysis. The engine supports both simulation mode (no API key needed) and live AI mode using Google Gemini API (gemini-2.0-flash model). It handles prompt building, API calls, JSON response parsing (including markdown-wrapped responses), and graceful fallback to simulation mode.

4. **Structured AI Prompt Template (diagnose_prompt.md — 131 lines)** — I engineered a comprehensive prompt template that forces the AI to act as a senior Cisco network engineer, analyze outputs systematically, classify issues by OSI layer, return strict JSON format, and cite specific evidence. The prompt includes 3 few-shot examples covering Layer 1, Layer 3, and Layer 4 scenarios.

5. **Interactive Streamlit Dashboard (app.py — 429 lines)** — I developed a professional web-based dashboard with:
   - **Dashboard Overview page** with key metrics, distribution charts, and activity feed
   - **Case Diagnosis page** with case selector, evidence viewer, side-by-side rule checker and AI results, and the HITL review gate (Approve/Edit/Reject)
   - **Audit Log and Responsible AI page** with full decision history and CSV export
   - **Batch Analysis page** for running diagnostics on all 30 cases with progress tracking
   - Premium dark theme with glassmorphism UI design and custom CSS

6. **Cisco Packet Tracer Lab (NetSage_AI_Lab.pkt)** — I created the network lab topology in Cisco Packet Tracer to simulate the troubleshooting scenarios used in the case dataset.

7. **Responsible AI Audit Log (model_audit_log.md)** — I conducted a thorough review of all 30 AI diagnoses, identified 7 cases where the AI produced incorrect results, documented the AI's error, the actual fault, why the AI was wrong, and the lessons learned from each correction. The overall AI agreement rate was 76.7%.

### My Key Contributions

| Contribution Area | Details |
|-------------------|---------|
| Data Engineering | Designed and created 30 structured troubleshooting cases with realistic Cisco IOS outputs |
| Rule-Based AI | Implemented 12 deterministic regex rules for reliable configuration error detection |
| Prompt Engineering | Designed a 131-line structured prompt with few-shot examples for AI diagnosis |
| AI Integration | Integrated Google Gemini API with simulation fallback and robust JSON parsing |
| Full-Stack Development | Built the complete Streamlit dashboard with 4 pages and HITL review gate |
| UI/UX Design | Created premium dark theme with glassmorphism cards, severity badges, and confidence indicators |
| Network Engineering | Created Cisco Packet Tracer lab topology matching the case scenarios |
| Testing and Validation | Conducted 5-stage testing: unit tests, simulation tests, live AI tests, end-to-end tests, and Packet Tracer validation |
| Responsible AI | Documented 7 AI error corrections with root cause analysis and lessons learned |
| Documentation | Wrote complete README, project report, summary document, and audit log |

### Testing and Real-Time Validation

I tested the prototype in real-time through a multi-stage process:

1. **Rule Checker Unit Testing** — Tested each of the 12 rules individually with crafted inputs. All rules passed with 100% accuracy.
2. **Simulation Mode Testing** — Verified all 30 cases produce correct simulated diagnoses matching expected faults.
3. **Live AI Testing** — Used Google Gemini API to diagnose all 30 cases, compared with ground truth, identified 7 incorrect diagnoses (76.7% accuracy).
4. **Dashboard End-to-End Testing** — Verified complete workflow: case selection, diagnosis, HITL review, audit logging, and CSV export.
5. **Packet Tracer Validation** — Applied recommended fix steps in the actual Packet Tracer lab and confirmed they resolve the issues.

### Results

| Metric | Value |
|--------|-------|
| Total Cases | 30 |
| Concept Categories | 16 |
| Rule Checker Rules | 12 |
| Rule Checker Accuracy | 100% |
| AI Agreement Rate | 76.7% |
| Corrected AI Responses | 7 |
| Source Code (Total Lines) | 855+ lines of Python |
| Dashboard Pages | 4 |

---

## Files I Created

| File | Description |
|------|-------------|
| src/app.py | Complete Streamlit dashboard with HITL gate |
| src/engine.py | Diagnostic orchestrator engine |
| src/checker.py | Deterministic rule checker (12 rules) |
| src/__init__.py | Python package marker |
| data/cases.csv | 30 troubleshooting case dataset |
| prompts/diagnose_prompt.md | Structured AI prompt template |
| docs/model_audit_log.md | Responsible AI audit report |
| system_config.json | Application configuration |
| requirements.txt | Python dependencies |
| NetSage_AI_Lab.pkt | Cisco Packet Tracer lab file |
| README.md | Project documentation |
| NetSage_AI_Project_Report.md | Comprehensive project report |
| NetSage_AI_Summary_Document.md | Solution summary document |

---

## Conclusion

As an individual participant, I designed, developed, tested, and documented the entire NetSage AI platform from scratch. The solution demonstrates a practical, responsible approach to AI-assisted network troubleshooting — combining deterministic reliability with AI intelligence and mandatory human oversight. The 76.7% AI agreement rate validates that while AI is a powerful assistive tool, human review remains essential in network infrastructure management.

---

NetSage AI — Developed as an Individual Submission
