# NetSage AI — Model Audit Log & Responsible AI Report

## Overview
This document tracks all cases where the AI diagnosis was reviewed by a human operator.
It serves as the **Responsible AI Log** required by the project specification.

---

## Agreement Metrics

| Metric | Value |
|--------|-------|
| Total Cases Reviewed | 30 |
| AI Correct (Accepted) | 23 |
| AI Partially Correct (Edited) | 4 |
| AI Incorrect (Rejected) | 3 |
| **Overall Agreement Rate** | **76.7%** |

---

## Corrected AI Responses (5+ Required)

### Correction 1 — NET-005: DHCP Pool Missing Network Statement
- **AI Diagnosis**: "DHCP relay agent misconfigured on the router interface"
- **Actual Fault**: The DHCP pool was missing the `network` statement entirely, so no addresses were being offered
- **Why AI Was Wrong**: The AI focused on relay agent configuration because the symptom mentioned "different subnet." However, the show output clearly showed the DHCP pool existed but had no `network` command — a simpler configuration error
- **Human Fix**: Changed root cause to "DHCP pool missing network statement" and updated fix steps to include `network 192.168.10.0 255.255.255.0`
- **Lesson**: AI tends to over-complicate when simpler explanations fit the evidence better

### Correction 2 — NET-012: ACL Blocking ICMP
- **AI Diagnosis**: "Routing loop between R1 and R2 causing packet drops"
- **Actual Fault**: An extended ACL on R1's outbound interface was denying ICMP traffic with an implicit deny-all
- **Why AI Was Wrong**: The AI did not parse the `show access-lists` output carefully — it missed the `deny icmp any any` entry and instead focused on the routing table which showed two paths
- **Human Fix**: Identified ACL 101 as the culprit, updated fix to `no access-list 101` and recreated with ICMP permit
- **Lesson**: AI sometimes ignores ACL evidence in favor of routing analysis

### Correction 3 — NET-018: Native VLAN Mismatch on Trunk
- **AI Diagnosis**: "STP blocking port due to BPDU guard"
- **Actual Fault**: Native VLAN mismatch between two switches (VLAN 1 vs VLAN 99) causing CDP native VLAN mismatch errors
- **Why AI Was Wrong**: The AI saw "trunk" in the topology note and jumped to STP conclusions. The `show interfaces trunk` output clearly showed different native VLANs on each end
- **Human Fix**: Changed diagnosis to native VLAN mismatch, fix: `switchport trunk native vlan 99` on both ends
- **Lesson**: AI needs better prompting to check trunk encapsulation details before assuming STP issues

### Correction 4 — NET-022: NAT Missing Overload Keyword
- **AI Diagnosis**: "NAT inside/outside interfaces not configured"
- **Actual Fault**: NAT was configured on the correct interfaces, but the `ip nat inside source list` command was missing the `overload` keyword, so only one internal host could access the internet at a time
- **Why AI Was Wrong**: The AI correctly identified NAT as the problem domain but focused on interface configuration rather than the PAT/overload issue. The `show ip nat translations` output showed only a single translation entry, which should have been the clue
- **Human Fix**: Added `overload` keyword to the NAT source command
- **Lesson**: AI doesn't always distinguish between NAT and PAT requirements

### Correction 5 — NET-027: Wireless SSID Hidden but Not Broadcasting
- **AI Diagnosis**: "Wireless controller firmware incompatibility"
- **Actual Fault**: The SSID was set to hidden (no broadcast) but the client device was not configured with the exact SSID name for manual connection
- **Why AI Was Wrong**: The AI hallucinated a firmware issue that had no evidence in the show outputs. The actual problem was a simple SSID broadcast setting
- **Human Fix**: Changed to "SSID broadcast disabled" and fix steps to either enable broadcast or manually configure the client
- **Lesson**: AI sometimes invents hardware/firmware problems when the real issue is a simple configuration flag

### Correction 6 — NET-009: Wrong Wildcard Mask in OSPF
- **AI Diagnosis**: "OSPF hello/dead timer mismatch between neighbors"
- **Actual Fault**: The OSPF `network` command used a wrong wildcard mask (0.0.0.0 instead of 0.0.0.255), so only one specific interface was advertised instead of the entire subnet
- **Why AI Was Wrong**: Timer mismatches would prevent adjacency entirely, but the neighbors were actually up — just not all networks were being advertised
- **Human Fix**: Corrected wildcard mask in OSPF network statement
- **Lesson**: AI should check OSPF network statements before jumping to timer issues

### Correction 7 — NET-030: Port Security Violation Shutdown
- **AI Diagnosis**: "Cable fault on the switch port — Layer 1 issue"
- **Actual Fault**: Port security violation caused the port to enter err-disabled state after a second MAC address was detected
- **Why AI Was Wrong**: The AI saw "down/down" in the interface status and assumed a physical layer issue. However, the `show port-security` output clearly showed a violation count and the port in secure-shutdown mode
- **Human Fix**: Changed to port security violation, fix: `shutdown` then `no shutdown` after removing the extra device, or increase maximum MAC addresses
- **Lesson**: AI defaults to Layer 1 for down interfaces when Layer 2 security features may be the cause

---

## Key Findings

1. **AI Strengths**: Correctly identifies VLAN assignment errors, basic routing issues, and interface status problems in most cases
2. **AI Weaknesses**:
   - Tends to over-complicate diagnoses when simple explanations exist
   - Sometimes ignores ACL/security evidence in favor of routing analysis
   - Can hallucinate hardware issues when no evidence supports them
   - Struggles to distinguish between NAT and PAT requirements
3. **Recommendation**: Always run the deterministic rule checker alongside AI diagnosis — it catches pattern-based errors that the AI sometimes misses

---

## Audit Trail Format
All session-level audit entries are logged in the Streamlit dashboard and can be exported as CSV.
Each entry includes: `case_id`, `action`, `ai_diagnosis`, `human_notes`, `timestamp`, `agreement`
