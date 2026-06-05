import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from cost_detector import detect_cost_flags

load_dotenv()


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set. Add it to your backend/.env file.")
    return OpenAI(api_key=api_key)


SYSTEM_PROMPT = """You are an expert Azure cloud cost optimization consultant.
Analyze the provided Azure resources and identify cost issues.
You will also receive pre-detected rule-based flags to help guide your analysis.
You MUST respond with ONLY valid JSON — no markdown, no code fences, no extra text.
"""

USER_PROMPT_TEMPLATE = """Analyze these Azure resources for cost optimization opportunities:

RESOURCES:
{resources_json}

PRE-DETECTED FLAGS (rule-based checks already identified):
{flags_json}

Use the pre-detected flags as a starting point and enrich them with your analysis.
Also identify any additional issues the rule-based checks may have missed.

Return a JSON object with this exact structure:
{{
  "summary": "Brief overview of the analysis",
  "total_resources": <int>,
  "issues": [
    {{
      "resource_name": "...",
      "resource_type": "...",
      "issue_type": "over-provisioned|unused|misconfigured|wrong-pricing-tier",
      "severity": "high|medium|low",
      "explanation": "...",
      "estimated_monthly_savings": "e.g. $50-$200",
      "fix_command": "az ... command to fix"
    }}
  ],
  "total_estimated_savings": "e.g. $200-$500/month",
  "quick_wins": ["...", "..."]
}}"""


def _build_scan_from_resources(resources: list[dict]) -> dict:
    """
    Convert the flat resource list from azure_scanner into the structured
    scan dict expected by cost_detector.detect_cost_flags().
    """
    scan: dict = {
        "vms": [],
        "disks": [],
        "storage_accounts": [],
        "public_ips": [],
        "load_balancers": [],
        "nsgs": [],
        "file_shares": [],
        "stale_hot_blobs": [],
    }

    for r in resources:
        rtype = (r.get("type") or "").lower()
        if "virtualmachines" in rtype and "extensions" not in rtype:
            scan["vms"].append(r)
        elif "disks" in rtype:
            scan["disks"].append(r)
        elif "storageaccounts" in rtype:
            scan["storage_accounts"].append(r)
        elif "publicipaddresses" in rtype:
            scan["public_ips"].append(r)
        elif "loadbalancers" in rtype:
            scan["load_balancers"].append(r)
        elif "networksecuritygroups" in rtype:
            scan["nsgs"].append(r)

    return scan


def analyze_costs(resources: list[dict]) -> dict:
    """
    1. Run rule-based cost_detector for fast deterministic flags.
    2. Pass both resources + flags to GPT-4o for enriched AI analysis.
    3. Return the merged result.
    """
    client = _get_client()

    # Step 1 — rule-based pre-detection
    scan = _build_scan_from_resources(resources)
    pre_flags = detect_cost_flags(scan)

    # Step 2 — send to GPT-4o with flags included
    resources_json = json.dumps(resources, indent=2)
    flags_json = json.dumps(pre_flags, indent=2) if pre_flags else "[]"
    prompt = USER_PROMPT_TEMPLATE.format(
        resources_json=resources_json,
        flags_json=flags_json,
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=4000,
    )

    content = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]

    result = json.loads(content)

    # Attach pre_flags to result for transparency
    result["pre_detected_flags"] = pre_flags
    result["pre_detected_count"] = len(pre_flags)

    return result