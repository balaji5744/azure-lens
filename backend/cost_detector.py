"""
cost_detector.py — Rule-based Azure cost issue detector.

Runs deterministic checks on scanned Azure resources BEFORE sending to GPT-4o.
This gives fast, reliable flags that the AI can then enrich with explanations
and fix commands.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

# Blobs older than this in a Hot tier are considered stale
STALE_BLOB_CUTOFF = datetime(2025, 1, 1, tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def detect_cost_flags(scan: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Run all cost detectors against a structured scan result.

    Args:
        scan: dict with keys matching what azure_scanner.build_scan() returns:
              vms, disks, storage_accounts, public_ips, load_balancers,
              nsgs, file_shares, stale_hot_blobs

    Returns:
        List of flag dicts produced by _flag().
    """
    flags: list[dict[str, Any]] = []

    flags.extend(_detect_oversized_vms(scan.get("vms", [])))
    flags.extend(_detect_orphaned_disks(scan.get("disks", [])))
    flags.extend(_detect_stale_hot_blobs(scan.get("stale_hot_blobs", [])))
    flags.extend(_detect_geo_redundant_storage(scan.get("storage_accounts", [])))
    flags.extend(_detect_redundant_storage_accounts(scan.get("storage_accounts", [])))
    flags.extend(_detect_unused_static_public_ips(scan.get("public_ips", [])))
    flags.extend(_detect_load_balancers_without_backends(scan.get("load_balancers", [])))
    flags.extend(_detect_permissive_nsgs(scan.get("nsgs", [])))
    flags.extend(_detect_oversized_os_disks(scan.get("vms", [])))
    flags.extend(_detect_unused_file_shares(scan.get("file_shares", [])))

    return flags


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _flag(
    *,
    category: str,
    severity: str,
    title: str,
    description: str,
    resource: str,
    recommendation: str,
    estimated_saving: str = "varies",
) -> dict[str, Any]:
    """Build a standardised cost flag dict."""
    return {
        "category": category,
        "severity": severity,
        "title": title,
        "description": description,
        "resource": resource,
        "recommendation": recommendation,
        "estimated_saving": estimated_saving,
    }


# ---------------------------------------------------------------------------
# Detector 1 — Oversized VMs
# ---------------------------------------------------------------------------

# SKUs considered "large" — anything with 8+ vCPUs in the name
_LARGE_VM_SIZES = {
    "Standard_D8s_v3", "Standard_D16s_v3", "Standard_D32s_v3",
    "Standard_D8s_v4", "Standard_D16s_v4", "Standard_D32s_v4",
    "Standard_D8s_v5", "Standard_D16s_v5", "Standard_D32s_v5",
    "Standard_E8s_v3", "Standard_E16s_v3", "Standard_E32s_v3",
    "Standard_F8s_v2", "Standard_F16s_v2", "Standard_F32s_v2",
    "Standard_DS4_v2", "Standard_DS5_v2",
    "Standard_D8_v3",  "Standard_D16_v3",
}


def _detect_oversized_vms(vms: list[dict]) -> list[dict]:
    flags = []
    for vm in vms:
        size = (vm.get("size") or vm.get("sku") or "").strip()
        name = vm.get("name", "unknown-vm")
        if size in _LARGE_VM_SIZES:
            flags.append(_flag(
                category="over-provisioned",
                severity="high",
                title=f"Oversized VM: {name}",
                description=(
                    f"VM '{name}' is using size '{size}' which has 8+ vCPUs. "
                    "If average CPU utilization is below 20%, a smaller SKU is likely sufficient."
                ),
                resource=name,
                recommendation=(
                    f"Consider downsizing to Standard_D4s_v5 or Standard_B4ms. "
                    f"Run: az vm resize --name {name} --resource-group <rg> --size Standard_D4s_v5"
                ),
                estimated_saving="$100–$400/month",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 2 — Orphaned disks
# ---------------------------------------------------------------------------

def _detect_orphaned_disks(disks: list[dict]) -> list[dict]:
    flags = []
    for disk in disks:
        name = disk.get("name", "unknown-disk")
        disk_state = disk.get("diskState") or disk.get("disk_state") or ""
        managed_by = disk.get("managedBy") or disk.get("managed_by") or ""
        if disk_state == "Unattached" or not managed_by:
            size_gb = disk.get("diskSizeGb") or disk.get("disk_size_gb") or "unknown"
            flags.append(_flag(
                category="unused",
                severity="medium",
                title=f"Orphaned disk: {name}",
                description=(
                    f"Disk '{name}' ({size_gb} GB) is not attached to any VM. "
                    "You are being charged for storage with no active use."
                ),
                resource=name,
                recommendation=(
                    f"Delete if no longer needed: "
                    f"az disk delete --name {name} --resource-group <rg> --yes"
                ),
                estimated_saving="$5–$50/month depending on size and tier",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 3 — Stale hot blobs
# ---------------------------------------------------------------------------

def _detect_stale_hot_blobs(blobs: list[dict]) -> list[dict]:
    flags = []
    for blob in blobs:
        name = blob.get("name", "unknown-blob")
        last_modified_raw = blob.get("lastModified") or blob.get("last_modified") or ""
        container = blob.get("container", "")
        storage_account = blob.get("storage_account", "")

        last_modified: datetime | None = None
        if last_modified_raw:
            try:
                last_modified = datetime.fromisoformat(
                    last_modified_raw.replace("Z", "+00:00")
                )
            except ValueError:
                pass

        if last_modified and last_modified < STALE_BLOB_CUTOFF:
            flags.append(_flag(
                category="misconfigured",
                severity="low",
                title=f"Stale blob in Hot tier: {name}",
                description=(
                    f"Blob '{name}' in container '{container}' (account: {storage_account}) "
                    f"was last modified on {last_modified.date()} and is stored in the Hot tier. "
                    "Infrequently accessed data costs significantly more in Hot vs Cool/Archive."
                ),
                resource=f"{storage_account}/{container}/{name}",
                recommendation=(
                    "Move to Cool or Archive tier, or configure a lifecycle management policy "
                    "to automatically transition blobs based on last-access time."
                ),
                estimated_saving="$2–$20/month per GB depending on tier",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 4 — Geo-redundant storage (GRS/GZRS) that may not be needed
# ---------------------------------------------------------------------------

_GRS_SKUS = {"Standard_GRS", "Standard_RAGRS", "Standard_GZRS", "Standard_RAGZRS"}


def _detect_geo_redundant_storage(storage_accounts: list[dict]) -> list[dict]:
    flags = []
    for sa in storage_accounts:
        name = sa.get("name", "unknown-storage")
        sku = (
            (sa.get("sku") or {}).get("name")
            or sa.get("sku_name")
            or ""
        )
        if sku in _GRS_SKUS:
            flags.append(_flag(
                category="misconfigured",
                severity="medium",
                title=f"Geo-redundant storage may be unnecessary: {name}",
                description=(
                    f"Storage account '{name}' uses '{sku}' which replicates data across regions. "
                    "For dev/test or non-critical data this is often unnecessary and costs ~2× more."
                ),
                resource=name,
                recommendation=(
                    f"Switch to LRS or ZRS if geo-redundancy is not required: "
                    f"az storage account update --name {name} --resource-group <rg> --sku Standard_LRS"
                ),
                estimated_saving="$10–$100/month",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 5 — Redundant / duplicate storage accounts
# ---------------------------------------------------------------------------

def _detect_redundant_storage_accounts(storage_accounts: list[dict]) -> list[dict]:
    flags = []
    if len(storage_accounts) >= 5:
        names = ", ".join(sa.get("name", "?") for sa in storage_accounts[:5])
        flags.append(_flag(
            category="unused",
            severity="low",
            title=f"High number of storage accounts ({len(storage_accounts)})",
            description=(
                f"There are {len(storage_accounts)} storage accounts in this resource group "
                f"(e.g. {names}...). Multiple accounts with low utilization can often be "
                "consolidated to reduce per-account overhead and simplify management."
            ),
            resource="multiple storage accounts",
            recommendation=(
                "Audit storage account usage. Merge low-traffic accounts where possible. "
                "Each account has a minimum monthly cost regardless of usage."
            ),
            estimated_saving="$5–$30/month per eliminated account",
        ))
    return flags


# ---------------------------------------------------------------------------
# Detector 6 — Unused static public IPs
# ---------------------------------------------------------------------------

def _detect_unused_static_public_ips(public_ips: list[dict]) -> list[dict]:
    flags = []
    for ip in public_ips:
        name = ip.get("name", "unknown-ip")
        allocation = (
            ip.get("publicIPAllocationMethod")
            or ip.get("allocation_method")
            or ""
        )
        associated = (
            ip.get("ipConfiguration")
            or ip.get("ip_configuration")
            or ip.get("natGateway")
        )
        if allocation == "Static" and not associated:
            flags.append(_flag(
                category="unused",
                severity="medium",
                title=f"Unattached static public IP: {name}",
                description=(
                    f"Public IP '{name}' is allocated as Static but is not associated with "
                    "any network interface, load balancer, or NAT gateway. "
                    "Azure charges for reserved static IPs even when not in use."
                ),
                resource=name,
                recommendation=(
                    f"Delete if not needed: "
                    f"az network public-ip delete --name {name} --resource-group <rg>"
                ),
                estimated_saving="~$3–$4/month per IP",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 7 — Load balancers without backend pools
# ---------------------------------------------------------------------------

def _detect_load_balancers_without_backends(load_balancers: list[dict]) -> list[dict]:
    flags = []
    for lb in load_balancers:
        name = lb.get("name", "unknown-lb")
        backend_pools = (
            lb.get("backendAddressPools")
            or lb.get("backend_address_pools")
            or []
        )
        # Pool exists but has no addresses
        empty = all(
            not (pool.get("backendIPConfigurations") or pool.get("loadBalancerBackendAddresses"))
            for pool in backend_pools
        ) if backend_pools else True

        if empty:
            flags.append(_flag(
                category="unused",
                severity="high",
                title=f"Load balancer with no backends: {name}",
                description=(
                    f"Load balancer '{name}' has no backend pool members. "
                    "It is not routing any traffic but you are still paying for it."
                ),
                resource=name,
                recommendation=(
                    f"Delete the load balancer if no longer needed: "
                    f"az network lb delete --name {name} --resource-group <rg>"
                ),
                estimated_saving="$15–$25/month",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 8 — Permissive NSGs (0.0.0.0/0 inbound on sensitive ports)
# ---------------------------------------------------------------------------

_SENSITIVE_PORTS = {22, 3389, 1433, 3306, 5432, 6379, 27017}


def _detect_permissive_nsgs(nsgs: list[dict]) -> list[dict]:
    flags = []
    for nsg in nsgs:
        name = nsg.get("name", "unknown-nsg")
        rules = (
            nsg.get("securityRules")
            or nsg.get("security_rules")
            or []
        )
        for rule in rules:
            direction = rule.get("direction", "")
            access = rule.get("access", "")
            source_prefix = rule.get("sourceAddressPrefix") or rule.get("source_address_prefix") or ""
            dest_port = rule.get("destinationPortRange") or rule.get("destination_port_range") or ""

            if direction == "Inbound" and access == "Allow" and source_prefix in ("*", "0.0.0.0/0", "Internet"):
                # Check if port is sensitive
                try:
                    port_int = int(dest_port)
                    is_sensitive = port_int in _SENSITIVE_PORTS
                except (ValueError, TypeError):
                    is_sensitive = dest_port == "*"

                if is_sensitive or dest_port == "*":
                    rule_name = rule.get("name", "unknown-rule")
                    flags.append(_flag(
                        category="misconfigured",
                        severity="high",
                        title=f"Permissive NSG rule: {name}/{rule_name}",
                        description=(
                            f"NSG '{name}' has rule '{rule_name}' that allows inbound traffic "
                            f"from ANY source (0.0.0.0/0) to port {dest_port}. "
                            "This is a security and compliance risk and may indicate an over-provisioned "
                            "or forgotten resource."
                        ),
                        resource=f"{name}/{rule_name}",
                        recommendation=(
                            f"Restrict source to specific IPs or remove the rule: "
                            f"az network nsg rule update --nsg-name {name} --name {rule_name} "
                            f"--resource-group <rg> --source-address-prefixes <your-ip>"
                        ),
                        estimated_saving="indirect — reduces attack surface",
                    ))
    return flags


# ---------------------------------------------------------------------------
# Detector 9 — Oversized OS disks
# ---------------------------------------------------------------------------

_OVERSIZED_OS_DISK_GB = 256  # anything above this is flagged


def _detect_oversized_os_disks(vms: list[dict]) -> list[dict]:
    flags = []
    for vm in vms:
        name = vm.get("name", "unknown-vm")
        os_disk = vm.get("osDisk") or vm.get("os_disk") or {}
        disk_size = os_disk.get("diskSizeGb") or os_disk.get("disk_size_gb")
        if disk_size and int(disk_size) > _OVERSIZED_OS_DISK_GB:
            flags.append(_flag(
                category="over-provisioned",
                severity="low",
                title=f"Oversized OS disk on VM: {name}",
                description=(
                    f"VM '{name}' has an OS disk of {disk_size} GB. "
                    f"Most workloads only need 64–128 GB for the OS. "
                    "Large OS disks cost more and the extra space is usually wasted."
                ),
                resource=name,
                recommendation=(
                    "Consider recreating the VM with a smaller OS disk (64–128 GB) "
                    "and attaching a separate data disk only if needed."
                ),
                estimated_saving="$5–$40/month",
            ))
    return flags


# ---------------------------------------------------------------------------
# Detector 10 — Unused file shares
# ---------------------------------------------------------------------------

_UNUSED_FILE_SHARE_QUOTA_GB = 100  # shares with quota > this and 0 usage are flagged


def _detect_unused_file_shares(file_shares: list[dict]) -> list[dict]:
    flags = []
    for share in file_shares:
        name = share.get("name", "unknown-share")
        storage_account = share.get("storage_account", "")
        quota = share.get("shareQuota") or share.get("share_quota") or 0
        used = share.get("usedGb") or share.get("used_gb") or 0

        if int(quota) >= _UNUSED_FILE_SHARE_QUOTA_GB and int(used) == 0:
            flags.append(_flag(
                category="unused",
                severity="medium",
                title=f"Unused file share: {name}",
                description=(
                    f"File share '{name}' in storage account '{storage_account}' "
                    f"has a quota of {quota} GB but 0 GB used. "
                    "You are paying for provisioned capacity that is entirely unused."
                ),
                resource=f"{storage_account}/{name}",
                recommendation=(
                    f"Delete if not needed: "
                    f"az storage share delete --name {name} --account-name {storage_account}"
                ),
                estimated_saving="$5–$50/month depending on quota",
            ))
    return flags