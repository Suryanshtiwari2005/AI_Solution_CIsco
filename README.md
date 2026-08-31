# 🔍 NetSage AI — Automated Network Diagnostic Platform

> AI-Assisted Troubleshooter for Cisco Packet Tracer Labs with Human-in-the-Loop Verification

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://netsage-ai.streamlit.app/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## 📋 Overview

NetSage AI is an intelligent network troubleshooting assistant designed for Cisco Packet Tracer lab environments. It combines **deterministic rule-based validation** with **AI-powered diagnosis** and a mandatory **Human-in-the-Loop (HITL) verification gate** to ensure safe and accurate remediation.

### Key Features

- 🧠 **Hybrid Diagnostics** — Rule engine + AI prompt engineering for comprehensive analysis
- 🛡️ **Human Review Gate** — Every diagnosis must be Approved, Edited, or Rejected by a human
- 📊 **Operations Dashboard** — Interactive Streamlit interface with real-time diagnostics
- 📝 **Audit Logging** — Tracks AI agreement rates, overrides, and corrections
- 🎯 **30+ Lab Cases** — Covering VLANs, routing, DHCP, DNS, ACLs, NAT, wireless, and more

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│              DATA TIER                       │
│  • cases.csv (30+ Packet Tracer scenarios)   │
│  • system_config.json                        │
├─────────────────────────────────────────────┤
│          DIAGNOSTIC CORE ENGINE              │
│  • checker.py  (Deterministic rule engine)   │
│  • engine.py   (Orchestrator + AI bridge)    │
│  • diagnose_prompt.md (Few-shot templates)   │
├─────────────────────────────────────────────┤
│        HUMAN-IN-THE-LOOP (HITL) GATE         │
│  • Streamlit Dashboard (app.py)              │
│  • Approve & Deploy / Edit / Reject          │
├─────────────────────────────────────────────┤
│           AUDIT & LOGGING                    │
│  • model_audit_log.md                        │
│  • Session-level CSV export                  │
└─────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
AI_Solution_Cisco/
├── data/
│   └── cases.csv                 # 30+ troubleshooting cases
├── prompts/
│   └── diagnose_prompt.md        # Structured AI prompt templates
├── src/
│   ├── __init__.py
│   ├── app.py                    # Streamlit dashboard (main entry)
│   ├── checker.py                # Deterministic rule-based checker
│   └── engine.py                 # Orchestrator engine
├── docs/
│   └── model_audit_log.md        # Responsible AI audit log
├── system_config.json            # App configuration
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Dashboard

```bash
cd src
streamlit run app.py
```

### 3. (Optional) Enable AI Mode

Set your Google Gemini API key to use real AI diagnosis instead of simulation:

```bash
# Windows
set GOOGLE_API_KEY=your-api-key-here

# Linux/Mac
export GOOGLE_API_KEY=your-api-key-here
```

Without an API key, the app runs in **Simulation Mode** using the expected faults from the dataset — perfect for demos and testing.

---

## 🔧 How It Works

1. **Select a Case** — Choose from 30+ pre-built Packet Tracer troubleshooting scenarios
2. **View Evidence** — See the symptom, topology, and raw `show` command outputs
3. **Run Diagnosis** — The system runs:
   - **Rule Checker**: Deterministic pattern matching for known config errors
   - **AI Engine**: LLM-powered root cause analysis with evidence extraction
4. **Human Review** — The operator must:
   - ✅ **Approve & Deploy** — Accept the diagnosis and fix steps
   - ✏️ **Edit Commands** — Modify the proposed CLI commands
   - ❌ **Reject** — Flag as false positive with explanation
5. **Audit Trail** — Every decision is logged for accountability

---

## 📊 Case Coverage

| Category | Examples | Count |
|----------|----------|-------|
| VLAN | Wrong assignment, missing VLAN | 3+ |
| Inter-VLAN Routing | Sub-interface down, wrong encapsulation | 3+ |
| DHCP | Missing pool, wrong exclusion | 2+ |
| DNS | Wrong server, not configured | 2+ |
| Routing (Static/OSPF) | Missing route, area mismatch | 3+ |
| ACL | Blocking traffic, wrong wildcard | 3+ |
| NAT/PAT | Missing inside/outside, no overload | 3+ |
| Default Gateway | Wrong gateway, subnet mismatch | 2+ |
| Trunk/STP | Native VLAN mismatch, STP issues | 2+ |
| Wireless | SSID hidden, security mismatch | 2+ |
| Port Security | Violation shutdown | 1+ |
| Layer 1 | Cable fault, interface down | 2+ |

---

## 🤖 Responsible AI

This project includes a comprehensive Responsible AI log documenting:
- **7 corrected AI responses** with detailed explanations
- **76.7% overall AI agreement rate** with human experts
- Key findings on AI strengths and weaknesses in network diagnostics

See [`docs/model_audit_log.md`](docs/model_audit_log.md) for the full report.

---

## 👥 Team

**Project 2 — Applied AI + Network Troubleshooting**

---

## 📄 License

This project is created for educational purposes as part of a Cisco networking + AI course.
