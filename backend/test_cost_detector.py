"""
test_cost_detector.py — Unit tests for every detector in cost_detector.py

Run with:
    pytest test_cost_detector.py -v
"""

import pytest
from cost_detector import (
    detect_cost_flags,
    _detect_oversized_vms,
    _detect_orphaned_disks,
    _detect_stale_hot_blobs,
    _detect_geo_redundant_storage,
    _detect_redundant_storage_accounts,
    _detect_unused_static_public_ips,
    _detect_load_balancers_without_backends,
    _detect_permissive_nsgs,
    _detect_oversized_os_disks,
    _detect_unused_file_shares,
)


# ===========================================================================
# Detector 1 — Oversized VMs
# ===========================================================================

class TestDetectOversizedVms:

    def test_flags_large_vm(self):
        vms = [{"name": "big-vm", "size": "Standard_D16s_v3"}]
        flags = _detect_oversized_vms(vms)
        assert len(flags) == 1
        assert flags[0]["resource"] == "big-vm"
        assert flags[0]["severity"] == "high"
        assert flags[0]["category"] == "over-provisioned"

    def test_no_flag_for_small_vm(self):
        vms = [{"name": "small-vm", "size": "Standard_B2s"}]
        flags = _detect_oversized_vms(vms)
        assert flags == []

    def test_no_flag_when_no_size(self):
        vms = [{"name": "vm-no-size"}]
        flags = _detect_oversized_vms(vms)
        assert flags == []

    def test_multiple_large_vms(self):
        vms = [
            {"name": "vm1", "size": "Standard_D8s_v3"},
            {"name": "vm2", "size": "Standard_D32s_v3"},
            {"name": "vm3", "size": "Standard_B2s"},
        ]
        flags = _detect_oversized_vms(vms)
        assert len(flags) == 2
        resources = [f["resource"] for f in flags]
        assert "vm1" in resources
        assert "vm2" in resources

    def test_empty_list(self):
        assert _detect_oversized_vms([]) == []


# ===========================================================================
# Detector 2 — Orphaned disks
# ===========================================================================

class TestDetectOrphanedDisks:

    def test_flags_unattached_disk(self):
        disks = [{"name": "orphan-disk", "diskState": "Unattached", "managedBy": ""}]
        flags = _detect_orphaned_disks(disks)
        assert len(flags) == 1
        assert flags[0]["resource"] == "orphan-disk"
        assert flags[0]["severity"] == "medium"

    def test_no_flag_for_attached_disk(self):
        disks = [{"name": "active-disk", "diskState": "Attached", "managedBy": "/subscriptions/.../vms/myvm"}]
        flags = _detect_orphaned_disks(disks)
        assert flags == []

    def test_flags_disk_with_no_managed_by(self):
        disks = [{"name": "no-owner-disk", "diskState": "Reserved"}]
        flags = _detect_orphaned_disks(disks)
        assert len(flags) == 1

    def test_empty_list(self):
        assert _detect_orphaned_disks([]) == []


# ===========================================================================
# Detector 3 — Stale hot blobs
# ===========================================================================

class TestDetectStaleHotBlobs:

    def test_flags_old_blob(self):
        blobs = [{
            "name": "old-backup.zip",
            "container": "backups",
            "storage_account": "mystorage",
            "lastModified": "2024-01-15T10:00:00Z",
        }]
        flags = _detect_stale_hot_blobs(blobs)
        assert len(flags) == 1
        assert flags[0]["severity"] == "low"
        assert flags[0]["category"] == "misconfigured"

    def test_no_flag_for_recent_blob(self):
        blobs = [{
            "name": "recent.zip",
            "container": "data",
            "storage_account": "mystorage",
            "lastModified": "2025-06-01T10:00:00Z",
        }]
        flags = _detect_stale_hot_blobs(blobs)
        assert flags == []

    def test_no_flag_when_no_date(self):
        blobs = [{"name": "no-date.zip", "container": "c", "storage_account": "s"}]
        flags = _detect_stale_hot_blobs(blobs)
        assert flags == []

    def test_empty_list(self):
        assert _detect_stale_hot_blobs([]) == []


# ===========================================================================
# Detector 4 — Geo-redundant storage
# ===========================================================================

class TestDetectGeoRedundantStorage:

    def test_flags_grs_account(self):
        accounts = [{"name": "mystorage", "sku": {"name": "Standard_GRS"}}]
        flags = _detect_geo_redundant_storage(accounts)
        assert len(flags) == 1
        assert flags[0]["resource"] == "mystorage"
        assert flags[0]["severity"] == "medium"

    def test_flags_ragrs_account(self):
        accounts = [{"name": "mystorage2", "sku": {"name": "Standard_RAGRS"}}]
        flags = _detect_geo_redundant_storage(accounts)
        assert len(flags) == 1

    def test_no_flag_for_lrs(self):
        accounts = [{"name": "cheapstore", "sku": {"name": "Standard_LRS"}}]
        flags = _detect_geo_redundant_storage(accounts)
        assert flags == []

    def test_no_flag_for_zrs(self):
        accounts = [{"name": "zrsstore", "sku": {"name": "Standard_ZRS"}}]
        flags = _detect_geo_redundant_storage(accounts)
        assert flags == []

    def test_empty_list(self):
        assert _detect_geo_redundant_storage([]) == []


# ===========================================================================
# Detector 5 — Redundant storage accounts
# ===========================================================================

class TestDetectRedundantStorageAccounts:

    def test_flags_when_5_or_more_accounts(self):
        accounts = [{"name": f"sa{i}"} for i in range(5)]
        flags = _detect_redundant_storage_accounts(accounts)
        assert len(flags) == 1
        assert flags[0]["severity"] == "low"

    def test_no_flag_when_fewer_than_5(self):
        accounts = [{"name": f"sa{i}"} for i in range(4)]
        flags = _detect_redundant_storage_accounts(accounts)
        assert flags == []

    def test_empty_list(self):
        assert _detect_redundant_storage_accounts([]) == []

    def test_exactly_5_accounts(self):
        accounts = [{"name": f"sa{i}"} for i in range(5)]
        flags = _detect_redundant_storage_accounts(accounts)
        assert len(flags) == 1


# ===========================================================================
# Detector 6 — Unused static public IPs
# ===========================================================================

class TestDetectUnusedStaticPublicIps:

    def test_flags_unattached_static_ip(self):
        ips = [{"name": "my-ip", "publicIPAllocationMethod": "Static", "ipConfiguration": None}]
        flags = _detect_unused_static_public_ips(ips)
        assert len(flags) == 1
        assert flags[0]["resource"] == "my-ip"
        assert flags[0]["severity"] == "medium"

    def test_no_flag_for_attached_static_ip(self):
        ips = [{"name": "used-ip", "publicIPAllocationMethod": "Static", "ipConfiguration": "/subscriptions/.../ipconfigs/abc"}]
        flags = _detect_unused_static_public_ips(ips)
        assert flags == []

    def test_no_flag_for_dynamic_ip(self):
        ips = [{"name": "dyn-ip", "publicIPAllocationMethod": "Dynamic", "ipConfiguration": None}]
        flags = _detect_unused_static_public_ips(ips)
        assert flags == []

    def test_empty_list(self):
        assert _detect_unused_static_public_ips([]) == []


# ===========================================================================
# Detector 7 — Load balancers without backends
# ===========================================================================

class TestDetectLoadBalancersWithoutBackends:

    def test_flags_lb_with_no_backend_pools(self):
        lbs = [{"name": "empty-lb", "backendAddressPools": []}]
        flags = _detect_load_balancers_without_backends(lbs)
        assert len(flags) == 1
        assert flags[0]["severity"] == "high"

    def test_flags_lb_with_empty_backend_pool(self):
        lbs = [{"name": "lb-empty-pool", "backendAddressPools": [{"backendIPConfigurations": []}]}]
        flags = _detect_load_balancers_without_backends(lbs)
        assert len(flags) == 1

    def test_no_flag_for_lb_with_backends(self):
        lbs = [{
            "name": "active-lb",
            "backendAddressPools": [{"backendIPConfigurations": ["/subscriptions/.../ipconfigs/vm1"]}]
        }]
        flags = _detect_load_balancers_without_backends(lbs)
        assert flags == []

    def test_empty_list(self):
        assert _detect_load_balancers_without_backends([]) == []


# ===========================================================================
# Detector 8 — Permissive NSGs
# ===========================================================================

class TestDetectPermissiveNsgs:

    def test_flags_open_ssh_rule(self):
        nsgs = [{
            "name": "my-nsg",
            "securityRules": [{
                "name": "allow-ssh",
                "direction": "Inbound",
                "access": "Allow",
                "sourceAddressPrefix": "*",
                "destinationPortRange": "22",
            }]
        }]
        flags = _detect_permissive_nsgs(nsgs)
        assert len(flags) == 1
        assert flags[0]["severity"] == "high"

    def test_flags_open_rdp_rule(self):
        nsgs = [{
            "name": "my-nsg",
            "securityRules": [{
                "name": "allow-rdp",
                "direction": "Inbound",
                "access": "Allow",
                "sourceAddressPrefix": "0.0.0.0/0",
                "destinationPortRange": "3389",
            }]
        }]
        flags = _detect_permissive_nsgs(nsgs)
        assert len(flags) == 1

    def test_flags_wildcard_port_rule(self):
        nsgs = [{
            "name": "my-nsg",
            "securityRules": [{
                "name": "allow-all-ports",
                "direction": "Inbound",
                "access": "Allow",
                "sourceAddressPrefix": "Internet",
                "destinationPortRange": "*",
            }]
        }]
        flags = _detect_permissive_nsgs(nsgs)
        assert len(flags) == 1

    def test_no_flag_for_restricted_source(self):
        nsgs = [{
            "name": "my-nsg",
            "securityRules": [{
                "name": "restricted-ssh",
                "direction": "Inbound",
                "access": "Allow",
                "sourceAddressPrefix": "10.0.0.5/32",
                "destinationPortRange": "22",
            }]
        }]
        flags = _detect_permissive_nsgs(nsgs)
        assert flags == []

    def test_no_flag_for_outbound_rule(self):
        nsgs = [{
            "name": "my-nsg",
            "securityRules": [{
                "name": "outbound-allow",
                "direction": "Outbound",
                "access": "Allow",
                "sourceAddressPrefix": "*",
                "destinationPortRange": "22",
            }]
        }]
        flags = _detect_permissive_nsgs(nsgs)
        assert flags == []

    def test_empty_list(self):
        assert _detect_permissive_nsgs([]) == []


# ===========================================================================
# Detector 9 — Oversized OS disks
# ===========================================================================

class TestDetectOversizedOsDisks:

    def test_flags_large_os_disk(self):
        vms = [{"name": "my-vm", "osDisk": {"diskSizeGb": 512}}]
        flags = _detect_oversized_os_disks(vms)
        assert len(flags) == 1
        assert flags[0]["resource"] == "my-vm"
        assert flags[0]["severity"] == "low"

    def test_no_flag_for_normal_os_disk(self):
        vms = [{"name": "my-vm", "osDisk": {"diskSizeGb": 128}}]
        flags = _detect_oversized_os_disks(vms)
        assert flags == []

    def test_no_flag_when_no_os_disk_info(self):
        vms = [{"name": "my-vm"}]
        flags = _detect_oversized_os_disks(vms)
        assert flags == []

    def test_boundary_value_256gb(self):
        # exactly 256 GB should NOT be flagged (must be > 256)
        vms = [{"name": "my-vm", "osDisk": {"diskSizeGb": 256}}]
        flags = _detect_oversized_os_disks(vms)
        assert flags == []

    def test_boundary_value_257gb(self):
        vms = [{"name": "my-vm", "osDisk": {"diskSizeGb": 257}}]
        flags = _detect_oversized_os_disks(vms)
        assert len(flags) == 1

    def test_empty_list(self):
        assert _detect_oversized_os_disks([]) == []


# ===========================================================================
# Detector 10 — Unused file shares
# ===========================================================================

class TestDetectUnusedFileShares:

    def test_flags_large_empty_share(self):
        shares = [{
            "name": "unused-share",
            "storage_account": "mystorage",
            "shareQuota": 500,
            "usedGb": 0,
        }]
        flags = _detect_unused_file_shares(shares)
        assert len(flags) == 1
        assert flags[0]["severity"] == "medium"

    def test_no_flag_for_used_share(self):
        shares = [{
            "name": "active-share",
            "storage_account": "mystorage",
            "shareQuota": 500,
            "usedGb": 150,
        }]
        flags = _detect_unused_file_shares(shares)
        assert flags == []

    def test_no_flag_for_small_empty_share(self):
        # quota below threshold should not be flagged
        shares = [{
            "name": "tiny-share",
            "storage_account": "mystorage",
            "shareQuota": 50,
            "usedGb": 0,
        }]
        flags = _detect_unused_file_shares(shares)
        assert flags == []

    def test_empty_list(self):
        assert _detect_unused_file_shares([]) == []


# ===========================================================================
# Integration — detect_cost_flags (full scan)
# ===========================================================================

class TestDetectCostFlagsIntegration:

    def test_empty_scan_returns_no_flags(self):
        flags = detect_cost_flags({})
        assert flags == []

    def test_full_scan_with_multiple_issues(self):
        scan = {
            "vms": [
                {"name": "big-vm", "size": "Standard_D16s_v3", "osDisk": {"diskSizeGb": 512}},
            ],
            "disks": [
                {"name": "orphan", "diskState": "Unattached"},
            ],
            "storage_accounts": [
                {"name": "grs-store", "sku": {"name": "Standard_GRS"}},
            ],
            "public_ips": [
                {"name": "idle-ip", "publicIPAllocationMethod": "Static", "ipConfiguration": None},
            ],
            "load_balancers": [
                {"name": "empty-lb", "backendAddressPools": []},
            ],
            "nsgs": [{
                "name": "open-nsg",
                "securityRules": [{
                    "name": "ssh-open",
                    "direction": "Inbound",
                    "access": "Allow",
                    "sourceAddressPrefix": "*",
                    "destinationPortRange": "22",
                }]
            }],
        }
        flags = detect_cost_flags(scan)
        assert len(flags) >= 6

        categories = [f["category"] for f in flags]
        assert "over-provisioned" in categories
        assert "unused" in categories
        assert "misconfigured" in categories

    def test_clean_resources_return_no_flags(self):
        scan = {
            "vms": [{"name": "small-vm", "size": "Standard_B2s", "osDisk": {"diskSizeGb": 64}}],
            "disks": [{"name": "attached", "diskState": "Attached", "managedBy": "/subscriptions/.../vms/vm1"}],
            "storage_accounts": [{"name": "lrs-store", "sku": {"name": "Standard_LRS"}}],
            "public_ips": [{"name": "used-ip", "publicIPAllocationMethod": "Static", "ipConfiguration": "/subs/..."}],
            "load_balancers": [{"name": "active-lb", "backendAddressPools": [{"backendIPConfigurations": ["/subs/..."]}]}],
            "nsgs": [],
        }
        flags = detect_cost_flags(scan)
        assert flags == []

    def test_returns_list_type(self):
        flags = detect_cost_flags({"vms": [], "disks": []})
        assert isinstance(flags, list)

    def test_each_flag_has_required_keys(self):
        scan = {
            "vms": [{"name": "big-vm", "size": "Standard_D16s_v3"}],
        }
        flags = detect_cost_flags(scan)
        required_keys = {"category", "severity", "title", "description", "resource", "recommendation"}
        for flag in flags:
            assert required_keys.issubset(flag.keys()), f"Flag missing keys: {flag}"