import re

def check_interface_down(show_output: str) -> list:
    errors = []
    # Matches 'FastEthernet0/0 ... administratively down down' or '... down down'
    pattern = re.compile(r'(\S+)\s+(?:[\d\.]+|unassigned)\s+\w+\s+\w+\s+(administratively down|down)\s+(down)', re.IGNORECASE)
    matches = pattern.findall(show_output)
    for match in matches:
        interface, status1, status2 = match
        errors.append({
            "rule": "Interface Down Detection",
            "detail": f"Interface {interface} is {status1}/{status2}.",
            "severity": "High",
            "layer": "Layer 1/2"
        })
    return errors

def check_duplicate_ip(show_output: str) -> list:
    errors = []
    # Extract IPs from interface brief
    pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
    ips = pattern.findall(show_output)
    # Filter common non-host IPs
    ips = [ip for ip in ips if ip not in ['0.0.0.0', '127.0.0.1', '255.255.255.255']]
    
    seen = set()
    duplicates = set()
    for ip in ips:
        if ip in seen:
            duplicates.add(ip)
        seen.add(ip)
    
    for ip in duplicates:
        errors.append({
            "rule": "Duplicate IP Detection",
            "detail": f"Duplicate IP address found: {ip}",
            "severity": "Critical",
            "layer": "Layer 3"
        })
    return errors

def check_subnet_mismatch(show_output: str) -> list:
    errors = []
    # A simple mock: look for %IP-4-DUPADDR or routing inconsistencies that hint at this
    if "subnet mismatch" in show_output.lower() or "overlaps with" in show_output.lower():
        errors.append({
            "rule": "Subnet Mismatch",
            "detail": "Possible subnet mask mismatch detected.",
            "severity": "High",
            "layer": "Layer 3"
        })
    return errors

def check_missing_default_route(show_output: str) -> list:
    errors = []
    if "Gateway of last resort is not set" in show_output or "0.0.0.0 0.0.0.0" not in show_output:
        if "show ip route" in show_output.lower():
            errors.append({
                "rule": "Missing Default Route",
                "detail": "No default route (0.0.0.0) configured.",
                "severity": "High",
                "layer": "Layer 3"
            })
    return errors

def check_vlan_mismatch(show_output: str) -> list:
    errors = []
    if "Native VLAN mismatch" in show_output or "VLANs not allowed" in show_output:
        errors.append({
            "rule": "VLAN Mismatch",
            "detail": "VLAN configuration or native VLAN mismatch detected.",
            "severity": "High",
            "layer": "Layer 2"
        })
    return errors

def check_gateway_mismatch(show_output: str) -> list:
    errors = []
    if "not on same subnet" in show_output.lower() or "unreachable gateway" in show_output.lower():
        errors.append({
            "rule": "Gateway Mismatch",
            "detail": "Default gateway does not match the subnet.",
            "severity": "Critical",
            "layer": "Layer 3"
        })
    return errors

def check_acl_deny(show_output: str) -> list:
    errors = []
    if re.search(r'deny\s+ip\s+any\s+any\s+log', show_output, re.IGNORECASE):
        errors.append({
            "rule": "ACL Deny Detection",
            "detail": "Explicit deny all statement found in ACL which might block traffic.",
            "severity": "Medium",
            "layer": "Layer 3/4"
        })
    return errors

def check_nat_missing_config(show_output: str) -> list:
    errors = []
    if "ip nat" in show_output.lower():
        if "ip nat inside" not in show_output.lower() or "ip nat outside" not in show_output.lower():
             if "interface" in show_output.lower() and "running-config" in show_output.lower():
                errors.append({
                    "rule": "NAT Missing Config",
                    "detail": "Missing 'ip nat inside' or 'ip nat outside' on interfaces.",
                    "severity": "High",
                    "layer": "Layer 3"
                })
    return errors

def check_ospf_area_mismatch(show_output: str) -> list:
    errors = []
    if "mismatched area" in show_output.lower() or "dead timer expired" in show_output.lower():
        errors.append({
            "rule": "OSPF Area Mismatch",
            "detail": "OSPF neighbor issue or area mismatch detected.",
            "severity": "Critical",
            "layer": "Layer 3"
        })
    return errors

def check_trunk_encapsulation(show_output: str) -> list:
    errors = []
    if "encapsulation dot1q" not in show_output.lower() and "switchport mode trunk" in show_output.lower():
        errors.append({
            "rule": "Trunk Encapsulation Issues",
            "detail": "Missing dot1q encapsulation on trunk port (if required by platform).",
            "severity": "Medium",
            "layer": "Layer 2"
        })
    return errors

def check_dhcp_pool_issues(show_output: str) -> list:
    errors = []
    if "ip dhcp pool" in show_output.lower():
        if "network" not in show_output.lower() and "default-router" not in show_output.lower():
            errors.append({
                "rule": "DHCP Pool Issues",
                "detail": "Incomplete DHCP pool configuration (missing network or default-router).",
                "severity": "High",
                "layer": "Layer 3"
            })
    return errors

def check_missing_overload_nat(show_output: str) -> list:
    errors = []
    pattern = re.compile(r'ip nat inside source list .* interface .*(?!overload)', re.IGNORECASE)
    if pattern.search(show_output) and "overload" not in show_output.lower():
         errors.append({
            "rule": "Missing Overload in NAT",
            "detail": "NAT configured without 'overload' keyword for PAT.",
            "severity": "High",
            "layer": "Layer 3"
        })
    return errors

def run_checks(show_output: str) -> dict:
    """Run all configuration checks against the provided show output."""
    errors = []
    
    # Run all check functions
    errors.extend(check_interface_down(show_output))
    errors.extend(check_duplicate_ip(show_output))
    errors.extend(check_subnet_mismatch(show_output))
    errors.extend(check_missing_default_route(show_output))
    errors.extend(check_vlan_mismatch(show_output))
    errors.extend(check_gateway_mismatch(show_output))
    errors.extend(check_acl_deny(show_output))
    errors.extend(check_nat_missing_config(show_output))
    errors.extend(check_ospf_area_mismatch(show_output))
    errors.extend(check_trunk_encapsulation(show_output))
    errors.extend(check_dhcp_pool_issues(show_output))
    errors.extend(check_missing_overload_nat(show_output))
    
    status = "ERRORS_DETECTED" if errors else "CLEAN"
    
    return {
        "status": status,
        "errors": errors
    }
