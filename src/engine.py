"""
NetSage AI - Diagnostic Engine
Orchestrates deterministic rule checks and AI-powered diagnosis.
Supports simulation mode (no API key) and live AI mode (Google Gemini).
"""

import os
import json
import pandas as pd
from pathlib import Path
import checker

try:
    import google.generativeai as genai
except ImportError:
    genai = None

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

_cases_df = None


def load_cases(csv_path: str = None) -> pd.DataFrame:
    """Load troubleshooting cases from CSV file."""
    global _cases_df
    if csv_path is None:
        csv_path = DATA_DIR / "cases.csv"
    try:
        _cases_df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error loading cases: {e}")
        _cases_df = pd.DataFrame()
    return _cases_df


def get_case(case_id: str) -> dict:
    """Get a single case by its ID."""
    if _cases_df is None:
        load_cases()
    if _cases_df.empty:
        return {}
    case_row = _cases_df[_cases_df["case_id"] == case_id]
    if case_row.empty:
        return {}
    return case_row.iloc[0].to_dict()


def build_prompt(case: dict) -> str:
    """Build the full LLM prompt by combining the template with case data."""
    prompt_path = PROMPTS_DIR / "diagnose_prompt.md"
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            template = f.read()
    except Exception:
        template = "You are a senior Cisco network engineer. Analyze this network issue and respond in JSON.\n\nSymptom: {symptom}\n\nShow Command Outputs:\n{show_outputs}"

    prompt = template
    prompt += "\n\n---\n\n## Case to Diagnose Now:\n\n"
    prompt += f"**Symptom:** {case.get('symptom', 'N/A')}\n\n"
    prompt += f"**Topology Note:** {case.get('topology_note', 'N/A')}\n\n"
    prompt += f"**Show Command Outputs:**\n```\n{case.get('show_outputs', 'N/A')}\n```\n\n"
    prompt += "Respond ONLY with a valid JSON object containing exactly these keys: root_cause, osi_layer, confidence, evidence, next_command, fix_steps."
    return prompt


def simulate_ai_diagnosis(case: dict, checker_results: dict) -> dict:
    """
    Generate a realistic simulated diagnosis based on the case's expected fault.
    Used when no API key is available (demo/simulation mode).
    """
    fault = case.get("expected_fault", "Unknown configuration issue")
    layer = case.get("osi_layer", "Layer 3")
    show_outputs = str(case.get("show_outputs", ""))
    concept = case.get("concept_tag", "General")

    # Build evidence from checker results if available
    evidence_parts = []
    if checker_results.get("errors"):
        for err in checker_results["errors"]:
            evidence_parts.append(err["detail"])
    if not evidence_parts:
        # Extract a snippet from show outputs as evidence
        lines = show_outputs.split("\n")
        for line in lines:
            if any(kw in line.lower() for kw in ["down", "deny", "mismatch", "missing", "error", "invalid"]):
                evidence_parts.append(line.strip())
                if len(evidence_parts) >= 2:
                    break
    if not evidence_parts:
        evidence_parts.append(f"Analysis of show command outputs indicates: {fault}")

    # Generate contextual fix steps based on concept tag
    fix_map = {
        "VLAN": ["Enter global config: configure terminal",
                  "Assign correct VLAN to interface: switchport access vlan <correct_vlan>",
                  "Verify with: show vlan brief"],
        "Inter-VLAN Routing": ["Enter interface config: interface <sub-interface>",
                                "Enable the sub-interface: no shutdown",
                                "Verify encapsulation: show interfaces <sub-interface>",
                                "Test connectivity: ping <target_ip>"],
        "DHCP": ["Enter DHCP pool config: ip dhcp pool <pool_name>",
                 "Set correct network: network <ip> <mask>",
                 "Set default router: default-router <gateway_ip>",
                 "Verify: show ip dhcp binding"],
        "DNS": ["Configure DNS server: ip name-server <dns_ip>",
                "Enable DNS lookup: ip domain-lookup",
                "Verify: nslookup <hostname>"],
        "Static Routing": ["Add missing route: ip route <dest_net> <mask> <next_hop>",
                           "Verify: show ip route",
                           "Test: ping <destination>"],
        "OSPF": ["Enter OSPF config: router ospf <process_id>",
                 "Fix network statement: network <ip> <wildcard> area <area_id>",
                 "Verify neighbors: show ip ospf neighbor"],
        "ACL": ["Review ACL: show access-lists",
                "Remove blocking rule: no access-list <number>",
                "Recreate with correct permit/deny order",
                "Verify: show ip interface <int> | include access"],
        "NAT": ["Configure NAT on interfaces: ip nat inside / ip nat outside",
                "Fix NAT rule: ip nat inside source list <acl> interface <int> overload",
                "Verify: show ip nat translations"],
        "Default Gateway": ["Set correct gateway on host device",
                           "Verify gateway reachability: ping <gateway_ip>",
                           "Check ARP: show arp"],
        "Trunk": ["Fix trunk config: switchport mode trunk",
                  "Set native VLAN: switchport trunk native vlan <vlan_id>",
                  "Verify: show interfaces trunk"],
        "Wireless": ["Check SSID broadcast settings",
                     "Verify security configuration matches client",
                     "Test: show dot11 associations"],
        "Port Security": ["Check port security status: show port-security interface <int>",
                         "Clear violation: shutdown / no shutdown",
                         "Adjust max MAC: switchport port-security maximum <num>"],
        "Subnet Mismatch": ["Fix IP address/mask: ip address <correct_ip> <correct_mask>",
                            "Verify: show ip interface brief",
                            "Test: ping <neighbor_ip>"],
        "STP": ["Check STP status: show spanning-tree",
                "Verify port roles and states",
                "Fix priority if needed: spanning-tree vlan <id> priority <value>"],
    }

    fix_steps = fix_map.get(concept, [
        f"Identify the misconfiguration related to: {fault}",
        "Apply correct settings in global config mode",
        "Verify connectivity with ping and show commands"
    ])

    # Determine a reasonable next command based on concept
    next_cmd_map = {
        "VLAN": "show vlan brief",
        "Inter-VLAN Routing": "show ip interface brief",
        "DHCP": "show ip dhcp pool",
        "DNS": "show running-config | include name-server",
        "Static Routing": "show ip route",
        "OSPF": "show ip ospf neighbor",
        "ACL": "show access-lists",
        "NAT": "show ip nat translations",
        "Default Gateway": "show ip route",
        "Trunk": "show interfaces trunk",
        "Wireless": "show dot11 associations",
        "Port Security": "show port-security",
        "Subnet Mismatch": "show ip interface brief",
        "STP": "show spanning-tree",
    }
    next_command = next_cmd_map.get(concept, "show running-config")

    return {
        "root_cause": fault,
        "osi_layer": layer,
        "confidence": "High",
        "evidence": " | ".join(evidence_parts),
        "next_command": next_command,
        "fix_steps": fix_steps,
    }


def diagnose_case(case: dict, use_ai: bool = True) -> dict:
    """
    Run full diagnosis pipeline: deterministic checker + AI/simulation.
    Returns structured diagnostic result.
    """
    show_outputs = str(case.get("show_outputs", ""))
    checker_results = checker.run_checks(show_outputs)

    api_key = os.environ.get("GOOGLE_API_KEY")
    mode = "simulation"
    ai_diagnosis = {}

    if use_ai and api_key and genai is not None:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            prompt = build_prompt(case)

            response = model.generate_content(prompt)
            clean_text = response.text.strip()
            if clean_text.startswith("```json"):
                clean_text = clean_text[7:]
            elif clean_text.startswith("```"):
                clean_text = clean_text[3:]
            if clean_text.endswith("```"):
                clean_text = clean_text[:-3]

            ai_diagnosis = json.loads(clean_text.strip())
            mode = "ai"
        except Exception as e:
            print(f"AI API error or JSON parsing failed: {e}")
            ai_diagnosis = simulate_ai_diagnosis(case, checker_results)
    else:
        ai_diagnosis = simulate_ai_diagnosis(case, checker_results)

    return {
        "case_id": case.get("case_id", "unknown"),
        "symptom": case.get("symptom", "unknown"),
        "checker_results": checker_results,
        "ai_diagnosis": ai_diagnosis,
        "mode": mode,
    }


def get_all_case_ids() -> list:
    """Return list of all case IDs."""
    if _cases_df is None:
        load_cases()
    if _cases_df.empty:
        return []
    return _cases_df["case_id"].tolist()


def get_case_stats() -> dict:
    """Return statistics about the case dataset."""
    if _cases_df is None:
        load_cases()
    if _cases_df.empty:
        return {"total_cases": 0, "by_severity": {}, "by_concept": {}, "by_layer": {}}

    return {
        "total_cases": len(_cases_df),
        "by_severity": _cases_df["severity"].value_counts().to_dict() if "severity" in _cases_df.columns else {},
        "by_concept": _cases_df["concept_tag"].value_counts().to_dict() if "concept_tag" in _cases_df.columns else {},
        "by_layer": _cases_df["osi_layer"].value_counts().to_dict() if "osi_layer" in _cases_df.columns else {},
    }
