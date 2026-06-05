import subprocess
import json


def run_az_command(args: list[str]) -> dict | list:
    """Run an Azure CLI command and return parsed JSON output."""
    try:
        result = subprocess.run(
            ["az"] + args,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            stderr = result.stderr.strip()
            if "az: command not found" in stderr or "not found" in stderr.lower():
                raise RuntimeError("Azure CLI is not installed. Please install it from https://aka.ms/installazurecliwindows")
            if "Please run 'az login'" in stderr or "az login" in stderr:
                raise RuntimeError("Not logged in to Azure CLI. Please run 'az login' first.")
            raise RuntimeError(f"Azure CLI error: {stderr}")
        return json.loads(result.stdout)
    except FileNotFoundError:
        raise RuntimeError("Azure CLI is not installed. Please install it from https://aka.ms/installazurecliwindows")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse Azure CLI output: {e}")


def list_resource_groups() -> list[str]:
    """Return list of resource group names."""
    groups = run_az_command(["group", "list", "-o", "json"])
    return [g["name"] for g in groups]


def list_resources(resource_group: str) -> list[dict]:
    """Fetch all resources in the given resource group."""
    raw = run_az_command(["resource", "list", "--resource-group", resource_group, "-o", "json"])
    resources = []
    for r in raw:
        resources.append({
            "name": r.get("name"),
            "type": r.get("type"),
            "location": r.get("location"),
            "sku": r.get("sku"),
            "tags": r.get("tags") or {},
            "id": r.get("id"),
            "kind": r.get("kind"),
            "resource_group": resource_group,
        })
    return resources
