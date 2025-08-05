import re
from difflib import get_close_matches

def check_contract_requirements(contract_text):
    normalized_text = contract_text.replace("\n", " ").lower()

    restriction_patterns = {
        "U.S. Persons only restriction": r"\b(all|any).*?(personnel|engineers|employees).*?(must|required|restricted).*?u\.s\. persons",
        "Foreign nationals prohibited": r"foreign national access.*?(prohibited|restricted|denied)",
        "Citizenship required": r"\bcitizenship\s+(required|restriction|must|only)\b",
        "Restricted to U.S. persons": r"\brestricted\s+to\s+(us|u\.s\.|united states)\s+persons\b",
        "U.S. Persons only": r"\b(only|must be)\s+(us|u\.s\.|united states)\s+persons?\b",
        "No foreign nationals": r"\bno\s+foreign\s+nationals\b",
        "TAA required": r"\btechnical assistance agreement\b.*?(required|needed|authorized)"
    }

    contract_restrictions = []
    general_refs = []

    for label, pattern in restriction_patterns.items():
        match = re.search(pattern, normalized_text)
        if match:
            start = max(0, match.start() - 100)
            end = match.end() + 100
            excerpt = normalized_text[start:end].strip()
            contract_restrictions.append(f"[{label}] ...{excerpt}...")

    general_patterns = [
        r"\bexport\s+compliance\b",
        r"\bexport\s+control laws\b",
        r"\bsubject to\b.*?(itar|ear|10\s*cfr\s*810)",
        r"\bregulatory\s+compliance\b"
    ]
    for pattern in general_patterns:
        matches = re.findall(pattern, normalized_text)
        if matches:
            general_refs.append(f"[match] {pattern}")

    return {
        "contract_restrictions": contract_restrictions,
        "general_contract_refs": general_refs
    }

def match_lines(contract_text, regulation_text, regulation_label, threshold=0.6):
    contract_lines = [line.strip() for line in contract_text.split("\n") if line.strip()]
    regulation_lines = [line.strip() for line in regulation_text.split("\n") if line.strip()]

    matches = []
    for line in contract_lines:
        close = get_close_matches(line.lower(), [r.lower() for r in regulation_lines], n=1, cutoff=threshold)
        if close:
            original_line = next((r for r in regulation_lines if r.lower() == close[0]), close[0])
            matches.append(original_line)

    return {"regulation": regulation_label, "matches": list(set(matches))}

def detect_810_keywords(contract_text):
    keywords = {
        "reactor": ["reactor", "neutron", "fission", "uranium", "fuel rod", "moderator", "criticality"],
        "fuel cycle": ["enrichment", "reprocessing", "spent fuel", "fuel fabrication", "isotope separation"],
        "simulation": ["monte carlo", "neutron transport", "reactor modeling", "core dynamics"],
        "DOE partnership": ["national lab", "department of energy", "DOE facility"]
    }

    found = []
    lower_text = contract_text.lower()

    for tag, terms in keywords.items():
        for term in terms:
            if term in lower_text:
                found.append(f"[{tag}] {term}")

    return list(set(found))

def suggest_possible_eccns(contract_text):
    eccn_map = {
        "3A001": ["semiconductor", "integrated circuit", "transistor", "electronics"],
        "4A003": ["computer", "processor", "server", "workstation"],
        "5A002": ["encryption", "crypto", "vpn", "firewall", "cipher"],
        "6A003": ["thermal imaging", "sensor", "lidar", "camera"],
        "7A103": ["navigation", "inertial", "gyroscope", "accelerometer"],
        "9A004": ["missile", "propulsion", "thruster", "launch vehicle", "aerospace"]
    }

    lower_text = contract_text.lower()
    matched = set()

    for eccn, keywords in eccn_map.items():
        for kw in keywords:
            if kw in lower_text:
                matched.add(eccn)

    return sorted(matched)

def check_itar_requirements(contract_text, itar_text):
    return match_lines(contract_text, itar_text, "ITAR")

def check_810_requirements(contract_text, cfr810_text):
    result = match_lines(contract_text, cfr810_text, "10 CFR 810")
    keyword_hits = detect_810_keywords(contract_text)
    if keyword_hits:
        result["keyword_matches"] = keyword_hits
    return result

def check_ear_requirements(contract_text, ear_text):
    result = match_lines(contract_text, ear_text, "EAR")
    result["possible_eccns"] = suggest_possible_eccns(contract_text)
    return result

def analyze_contract(contract_text, regulations):
    flags = []
    controlling_reg = None
    restricted_countries = []
    report = []

    contract_results = check_contract_requirements(contract_text)
    contract_restrictions = contract_results["contract_restrictions"]
    general_refs = contract_results["general_contract_refs"]

    report.append("**Contract Restrictions**")
    if contract_restrictions:
        for line in contract_restrictions:
            report.append(f"- {line}")
        report.append("These restrictions override regulation defaults if more stringent.")
        flags.append("contract_override")
    else:
        report.append("- No contract-imposed export control restrictions found.")

    itar_results = check_itar_requirements(contract_text, regulations.get("itar", ""))
    report.append("\n**ITAR Regulation Check**")
    if itar_results["matches"]:
        for match in itar_results["matches"]:
            report.append(f"- {match}")
        flags.append("itar")
        report.append("itar-controlled content detected")  # detection marker
        report.append("\nExplanation (ITAR):")
        report.append("This project appears to be regulated under ITAR due to the presence of defense-related technical data or munitions list references.")
    else:
        report.append("- No ITAR-related content detected.")
        report.append("\nExplanation (ITAR):")
        report.append("This project does not appear to be regulated by this regulation.")

    cfr810_results = check_810_requirements(contract_text, regulations.get("10cfr810", ""))
    report.append("\n**10 CFR 810 Regulation Check**")
    if cfr810_results["matches"]:
        for match in cfr810_results["matches"]:
            report.append(f"- {match}")
        flags.append("cfr810")
        report.append("10 cfr 810-related content detected")  # detection marker
        explain_input = cfr810_results["matches"]
    elif cfr810_results.get("keyword_matches"):
        report.append("Potential 10 CFR 810 triggers based on keywords:")
        for km in cfr810_results["keyword_matches"]:
            report.append(f"- {km}")
        flags.append("cfr810")
        report.append("10 cfr 810-related content detected")  # detection marker
        explain_input = cfr810_results["keyword_matches"]
    else:
        report.append("- No 10 CFR 810 triggers or keywords found.")
        explain_input = []

    report.append("\n**Explanation (10 CFR 810)**")
    if explain_input:
        report.append("This project may fall under **10 CFR 810** due to references to nuclear technology, uranium, neutron transport, or partnerships involving the U.S. Department of Energy.")
        report.append("If regulated under **10 CFR 810**, project personnel must be:\n- U.S. citizens\n- Lawful permanent residents\n- Or nationals of countries listed in **Appendix A** of the regulation")
        report.append("**Appendix A Countries** (eligible without specific DOE authorization): [[TABLE_APPENDIX_A]]")
    else:
        report.append("This project does not appear to be regulated by this regulation.")

    ear_results = check_ear_requirements(contract_text, regulations.get("ear", ""))
    report.append("\n**EAR Regulation Check**")
    if ear_results["matches"]:
        for match in ear_results["matches"]:
            report.append(f"- {match}")
        flags.append("ear")
        report.append("ear-related content detected")  # detection marker
        report.append("\nExplanation (EAR):")
        report.append("This project may be regulated under EAR due to dual-use technologies or commercial control list references.")
    else:
        report.append("- No EAR-related content detected.")
        report.append("\nExplanation (EAR):")
        report.append("This project does not appear to be regulated by this regulation.")

    if ear_results.get("possible_eccns"):
        report.append("Suggested ECCNs:")
        for eccn in ear_results["possible_eccns"]:
            report.append(f"- {eccn}")

    if general_refs:
        report.append("\n**General Export Control References**")
        for line in general_refs:
            report.append(f"- {line}")

    report.append("\n**Compliance Guidance**")
    if "contract_override" in flags:
        report.append("- Follow contract restrictions: U.S. Persons only.")
        report.append("- Do not assign foreign nationals unless a TAA is secured.")
    elif "itar" in flags:
        report.append("- Regulated under ITAR. U.S. Persons only unless authorized.")
    elif "cfr810" in flags:
        report.append("- Regulated under 10 CFR 810. DOE authorization may apply.")
    elif "ear" in flags:
        report.append("- Regulated under EAR. Dual-use concerns may apply.")
    else:
        report.append("- No export control restrictions identified.")

    # 🧠 Decide which regulation controls and who is restricted
    if "contract_override" in flags:
        controlling_reg = "Contract Restriction"
        restricted_countries = ["All Foreign Nationals"]
    elif "itar" in flags:
        controlling_reg = "ITAR"
        restricted_countries = ["All Foreign Nationals"]
    elif "cfr810" in flags:
        controlling_reg = "10 CFR 810"
        restricted_countries = ["Appendix A Eligible Only"]  # Marker used for logic only, not to display
    elif "ear" in flags:
        controlling_reg = "EAR"
        restricted_countries = []  # May be allowed with license

    return "\n\n".join(report), controlling_reg, restricted_countries

    return "\n\n".join(report), controlling_reg, restricted_countries

def extract_eligible_staff(df, restricted_countries, appendix_a_list=None):
    def is_eligible(citizenship):
        citizenship = str(citizenship).lower()

        # ITAR or Contract Restriction
        if any("all foreign nationals" in rc.lower() for rc in restricted_countries):
            return "us" in citizenship or "united states" in citizenship

        # 10 CFR 810
        if any("appendix a" in rc.lower() for rc in restricted_countries):
            return (
                "us" in citizenship or
                "united states" in citizenship or
                any(country.lower() in citizenship for country in (appendix_a_list or []))
            )

        # EAR or unrestricted
        return True

    return df[df["citizenship"].apply(is_eligible)]



