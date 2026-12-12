"""Synthetic reference model for ITG-GEO-TEST-001. No external services or real data."""
from __future__ import annotations
import hashlib
import json
import unicodedata
import unittest
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta

NOW = datetime(2026, 12, 12, 16, 0, tzinfo=timezone.utc)

@dataclass(frozen=True)
class Node:
    node_id: str
    node_type: str
    country: str
    status: str = "APPROVED"
    evidence_valid: bool = True

@dataclass
class Deal:
    deal_id: str = "TEST-DEAL-001"
    version_id: str = "TEST-V1"
    version_no: int = 1
    snapshot_hash: str = "TEST-SNAPSHOT-A"
    policy_version: str = "TEST-POLICY-1"
    nodes: list[Node] = field(default_factory=list)
    required_types: tuple[str, ...] = ("origin", "destination", "transit")

ALIASES = {
    "iran": "IR", "иран": "IR", "iran islamic republic of": "IR",
    "ir": "IR", "irn": "IR", "364": "IR",
    "testland": "TL", "тестланд": "TL",
    "approvedia": "AP", "blockedia": "BK",
}
ISO = {"IR": "IR", "IRN": "IR", "364": "IR", "TL": "TL", "AP": "AP", "BK": "BK"}
POLICY = {"TL": "APPROVED", "AP": "APPROVED", "BK": "BLOCKED"}

class ScreeningModel:
    """Small deterministic model of the documented decision invariants."""

    def __init__(self):
        self.idempotency = {}
        self.events = set()
        self.audit = []

    @staticmethod
    def normalize(value):
        raw = unicodedata.normalize("NFC", str(value)).strip().casefold()
        if raw in ALIASES:
            return ALIASES[raw], "EXACT_ALIAS"
        upper = raw.upper()
        if upper in ISO:
            return ISO[upper], "ISO"
        if "iran" in raw or "иран" in raw:
            return None, "AMBIGUOUS_ALIAS"
        return None, "UNKNOWN"

    def screen(self, deal, *, source_available=True, route_complete=True,
               registry_version="TEST-REG-1", caller_fields=None,
               alias_collision=False):
        if caller_fields and ({"allow_override", "policy_version", "snapshot", "country_status"} & set(caller_fields)):
            return {"status": "HOLD", "reasons": ["UNTRUSTED_CALLER_FIELD"]}
        reasons = []
        decisions = []
        confirmed_block = False
        if not source_available:
            reasons.append("SOURCE_UNAVAILABLE")
        if not route_complete:
            reasons.append("ROUTE_INCOMPLETE")
        if alias_collision:
            reasons.append("ALIAS_COLLISION")
        present = {node.node_type for node in deal.nodes}
        if not set(deal.required_types).issubset(present):
            reasons.append("MISSING_REQUIRED_ROUTE_NODE")
        for node in deal.nodes:
            canonical, match = self.normalize(node.country)
            if match in ("UNKNOWN", "AMBIGUOUS_ALIAS"):
                reasons.append("UNKNOWN_GEO" if match == "UNKNOWN" else "AMBIGUOUS_ALIAS")
                decisions.append((node.node_id, "HOLD"))
                continue
            if canonical == "IR":
                confirmed_block = True
                reasons.append("GEO_BLOCK_IR")
                decisions.append((node.node_id, "FAIL"))
                continue
            status = node.status if node.status != "APPROVED" else POLICY.get(canonical, "NOT_APPROVED")
            if status == "BLOCKED":
                confirmed_block = True
                reasons.append("GEO_BLOCKED")
            elif status != "APPROVED":
                reasons.append("GEO_NOT_APPROVED")
            if not node.evidence_valid:
                reasons.append("EVIDENCE_EXPIRED")
            decisions.append((node.node_id, "FAIL" if status == "BLOCKED" else
                              ("PASS" if status == "APPROVED" and node.evidence_valid else "HOLD")))
        status = "FAIL" if confirmed_block else ("HOLD" if reasons else "PASS")
        result = {
            "status": status, "reasons": sorted(set(reasons)),
            "deal_version_id": deal.version_id, "snapshot_hash": deal.snapshot_hash,
            "policy_version": deal.policy_version, "registry_version": registry_version,
            "nodes": decisions,
        }
        self.audit.append(result.copy())
        return result

    @staticmethod
    def validate_clearance(clearance, deal, *, now=NOW):
        valid = (
            clearance.get("status") == "PASS"
            and clearance.get("deal_version_id") == deal.version_id
            and clearance.get("snapshot_hash") == deal.snapshot_hash
            and clearance.get("policy_version") == deal.policy_version
            and clearance.get("valid_until", now + timedelta(seconds=1)) > now
        )
        return {"valid": valid, "status": "PASS" if valid else "HOLD"}

    def request(self, key, payload):
        canonical = json.dumps(payload, sort_keys=True)
        if key in self.idempotency:
            old, resource = self.idempotency[key]
            if old != canonical:
                return {"http": 409, "resource": None}
            return {"http": 202, "resource": resource}
        resource = "TEST-SCREEN-" + str(len(self.idempotency) + 1)
        self.idempotency[key] = (canonical, resource)
        return {"http": 202, "resource": resource}

    def consume_event(self, event_id):
        before = len(self.events)
        self.events.add(event_id)
        return len(self.events) == before

    @staticmethod
    def audit_hash(event):
        return hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()


def good_deal():
    return Deal(nodes=[
        Node("TEST-ORIGIN", "origin", "TL"),
        Node("TEST-DEST", "destination", "AP"),
        Node("TEST-TRANSIT", "transit", "TL"),
    ])


class GeographyScreeningTests(unittest.TestCase):
    def setUp(self):
        self.model = ScreeningModel()
        self.deal = good_deal()

    def add(self, node):
        self.deal.nodes.append(node)

    def test_GEO_001_ir_destination_fails(self):
        self.deal.nodes[1] = Node("TEST-DEST", "destination", "IR")
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_002_irn_origin_fails(self):
        self.deal.nodes[0] = Node("TEST-ORIGIN", "origin", "IRN")
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_003_numeric_364_transit_fails(self):
        self.deal.nodes[2] = Node("TEST-TRANSIT", "transit", "364")
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_004_exact_alias_iran_fails(self):
        self.deal.nodes[2] = Node("TEST-TRANSIT", "transit", " Иран ")
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_005_ir_any_material_node_fails(self):
        self.add(Node("TEST-BANK", "bank", "IR"))
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_006_blocked_transit_fails(self):
        self.deal.nodes[2] = Node("TEST-TRANSIT", "transit", "BK")
        self.assertEqual(self.model.screen(self.deal)["status"], "FAIL")

    def test_GEO_007_not_approved_holds(self):
        self.deal.nodes[1] = Node("TEST-DEST", "destination", "ZZ")
        self.assertEqual(self.model.screen(self.deal)["status"], "HOLD")

    def test_GEO_008_unknown_iso_holds(self):
        self.deal.nodes[0] = Node("TEST-ORIGIN", "origin", "QXQ")
        self.assertEqual(self.model.screen(self.deal)["status"], "HOLD")

    def test_GEO_009_alias_collision_holds(self):
        self.assertEqual(self.model.screen(self.deal, alias_collision=True)["status"], "HOLD")

    def test_GEO_010_missing_transit_holds(self):
        self.deal.nodes = [n for n in self.deal.nodes if n.node_type != "transit"]
        self.assertEqual(self.model.screen(self.deal)["status"], "HOLD")

    def test_GEO_011_source_unavailable_holds(self):
        self.assertEqual(self.model.screen(self.deal, source_available=False)["status"], "HOLD")

    def test_GEO_012_version_n_clearance_not_valid_for_n_plus_1(self):
        clearance = {"status": "PASS", "deal_version_id": "TEST-V1",
                     "snapshot_hash": "TEST-SNAPSHOT-A", "policy_version": "TEST-POLICY-1"}
        self.deal.version_id = "TEST-V2"
        self.assertFalse(self.model.validate_clearance(clearance, self.deal)["valid"])

    def test_GEO_013_snapshot_change_invalidates_clearance(self):
        clearance = {"status": "PASS", "deal_version_id": "TEST-V1",
                     "snapshot_hash": "TEST-SNAPSHOT-A", "policy_version": "TEST-POLICY-1"}
        self.deal.snapshot_hash = "TEST-SNAPSHOT-B"
        self.assertFalse(self.model.validate_clearance(clearance, self.deal)["valid"])

    def test_GEO_014_expired_evidence_holds(self):
        self.deal.nodes[0] = Node("TEST-ORIGIN", "origin", "TL", evidence_valid=False)
        self.assertEqual(self.model.screen(self.deal)["status"], "HOLD")

    def test_GEO_015_all_approved_complete_pass(self):
        self.assertEqual(self.model.screen(self.deal)["status"], "PASS")

    def test_GEO_016_caller_override_rejected(self):
        result = self.model.screen(self.deal, caller_fields={"allow_override": True})
        self.assertEqual(result["status"], "HOLD")

    def test_GEO_017_idempotency_same_payload_same_resource(self):
        first = self.model.request("TEST-KEY", {"deal": "TEST-DEAL-001"})
        second = self.model.request("TEST-KEY", {"deal": "TEST-DEAL-001"})
        self.assertEqual(first, second)

    def test_GEO_018_confirmed_block_survives_dependency_failure(self):
        self.deal.nodes[2] = Node("TEST-TRANSIT", "transit", "IR")
        self.assertEqual(self.model.screen(self.deal, source_available=False)["status"], "FAIL")

    def test_GEO_019_duplicate_event_is_idempotent(self):
        self.assertFalse(self.model.consume_event("TEST-EVENT-1"))
        self.assertTrue(self.model.consume_event("TEST-EVENT-1"))

    def test_GEO_020_audit_tampering_detectable(self):
        event = {"id": "TEST-AUDIT-1", "decision": "HOLD"}
        original = self.model.audit_hash(event)
        event["decision"] = "PASS"
        self.assertNotEqual(original, self.model.audit_hash(event))


if __name__ == "__main__":
    unittest.main(verbosity=2)
