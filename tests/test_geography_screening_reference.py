"""Synthetic reference model for ITG geography screening; NOT production code."""
import hashlib
import json
import re
import unicodedata
import unittest
from datetime import datetime, timezone, timedelta

IR_CODES = {"IR", "IRN", "364"}
IR_ALIASES = {
    "iran", "islamic republic of iran", "iran, islamic republic of",
    "иран", "исламская республика иран",
}
TEST_CODES = {"US", "GB", "DE", "FR", "NL", "AE", "TR"}
POLICY = {
    "version": "TEST-POLICY-1",
    "countries": {
        "US": "APPROVED", "GB": "APPROVED", "DE": "APPROVED",
        "NL": "APPROVED", "AE": "APPROVED", "TR": "APPROVED",
        "FR": "NOT_APPROVED",
    },
}


def normalize_geo(value):
    """Resolve only exact, version-controlled synthetic identifiers."""
    if isinstance(value, dict):
        code = normalize_geo(value.get("code", "")) if value.get("code") else None
        name = normalize_geo(value.get("name", "")) if value.get("name") else None
        if code and code["status"] == "BLOCKED":
            return code
        if name and name["status"] == "BLOCKED":
            return name
        if code and name and code["code"] != name["code"]:
            return {"code": None, "status": "REVIEW_REQUIRED", "reason": "IDENTIFIER_NAME_CONFLICT"}
        return code or name or {"code": None, "status": "NOT_FOUND", "reason": "GEO_IDENTIFIER_MISSING"}

    raw = unicodedata.normalize("NFC", str(value or "")).strip()
    folded = re.sub(r"\s+", " ", raw.casefold())
    upper = raw.upper()
    if upper in IR_CODES or folded in IR_ALIASES:
        return {"code": "IR", "status": "RESOLVED", "reason": "GEOGRAPHY_REGISTRY_MATCH"}
    if "iran" in folded or "иран" in folded:
        return {"code": None, "status": "REVIEW_REQUIRED", "reason": "POSSIBLE_IR_ALIAS"}
    if upper in TEST_CODES:
        return {"code": upper, "status": "RESOLVED", "reason": "ISO_ALPHA2"}
    names = {
        "UNITED STATES": "US", "UNITED KINGDOM": "GB", "GERMANY": "DE",
        "FRANCE": "FR", "NETHERLANDS": "NL", "UNITED ARAB EMIRATES": "AE",
        "TURKEY": "TR", "IRAN": "IR", "ISLAMIC REPUBLIC OF IRAN": "IR",
        "ИРАН": "IR", "ИСЛАМСКАЯ РЕСПУБЛИКА ИРАН": "IR",
    }
    if upper in names:
        return {"code": names[upper], "status": "RESOLVED", "reason": "TEST_ALIAS"}
    return {"code": None, "status": "NOT_FOUND", "reason": "UNKNOWN_GEO_IDENTIFIER"}


def screen_deal(snapshot, policy, dependency_error=False):
    required = {"origin", "destination"} | set(snapshot.get("required_node_types", []))
    exclusions = set()
    exclusion_errors = []
    for item in snapshot.get("deal_exclusions", []):
        resolved_exclusion = normalize_geo(item)
        if resolved_exclusion["status"] == "RESOLVED":
            exclusions.add(resolved_exclusion["code"])
        else:
            exclusion_errors.append(resolved_exclusion["reason"])
    nodes = snapshot.get("nodes") or []
    seen = {node.get("type") for node in nodes}
    reasons, evaluated, blocked = [], [], False
    reasons.extend("DEAL_EXCLUSION_UNRESOLVED:" + reason for reason in exclusion_errors)

    if not snapshot.get("deal_id") or not snapshot.get("deal_version_id") or not snapshot.get("snapshot_hash"):
        reasons.append("DEAL_SNAPSHOT_INCOMPLETE")
    if snapshot.get("policy_version") != policy.get("version"):
        reasons.append("POLICY_VERSION_MISMATCH")
    reasons.extend("REQUIRED_NODE_MISSING:" + t for t in sorted(required - seen))

    for node in nodes:
        resolved = normalize_geo(node.get("country"))
        code, status = resolved["code"], resolved["status"]
        if status == "RESOLVED" and code in exclusions:
            blocked = True
            status = "DEAL_SCOPE_EXCLUDED"
            reasons.append("DEAL_SCOPE_GEO_EXCLUSION:" + str(node.get("id", "unknown")) + ":" + str(code))
        elif status == "RESOLVED":
            status = policy.get("countries", {}).get(code, "NOT_APPROVED")
            if status == "BLOCKED":
                blocked = True
            elif status != "APPROVED":
                reasons.append(f"GEO_NOT_CLEARED:{node.get('id', 'unknown')}:{status}")
        else:
            reasons.append(f"GEO_UNRESOLVED:{node.get('id', 'unknown')}:{resolved['reason']}")
        evaluated.append({"id": node.get("id"), "type": node.get("type"), "code": code, "status": status})

    if dependency_error:
        reasons.append("SCREENING_DEPENDENCY_UNAVAILABLE")
    if blocked:
        status = "FAIL"
        reasons.insert(0, "BLOCKED_GEOGRAPHY_PRESENT")
    elif reasons or dependency_error:
        status = "HOLD"
    else:
        status = "PASS"
    return {
        "status": status, "deal_id": snapshot.get("deal_id"),
        "deal_version_id": snapshot.get("deal_version_id"),
        "snapshot_hash": snapshot.get("snapshot_hash"),
        "policy_version": policy.get("version"), "deal_exclusions": sorted(exclusions), "reason_codes": reasons,
        "evaluated_nodes": evaluated,
    }


def validate_clearance(result, snapshot, policy, now=None):
    now = now or datetime.now(timezone.utc)
    if result.get("status") != "PASS":
        return False
    if result.get("deal_id") != snapshot.get("deal_id"):
        return False
    if result.get("deal_version_id") != snapshot.get("deal_version_id"):
        return False
    if result.get("snapshot_hash") != snapshot.get("snapshot_hash"):
        return False
    if result.get("policy_version") != policy.get("version"):
        return False
    expiry = result.get("valid_until")
    return not expiry or datetime.fromisoformat(expiry.replace("Z", "+00:00")) > now


def validate_request_payload(payload):
    return set(payload).issubset({"requested_by", "reason", "force_refresh"})


class IdempotencyLedger:
    def __init__(self):
        self.items = {}

    def submit(self, key, payload):
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if key in self.items:
            old_digest, resource = self.items[key]
            if old_digest != digest:
                raise ValueError("IDEMPOTENCY_CONFLICT")
            return "REPLAY", resource
        resource = "TEST-SCREEN-" + digest[:12]
        self.items[key] = (digest, resource)
        return "CREATED", resource


def seal_audit_events(payloads):
    previous, result = "GENESIS", []
    for payload in payloads:
        event = dict(payload)
        event["hash"] = hashlib.sha256(
            (previous + json.dumps(payload, sort_keys=True)).encode()
        ).hexdigest()
        result.append(event)
        previous = event["hash"]
    return result


def audit_chain_valid(events):
    previous = "GENESIS"
    for event in events:
        supplied = event.get("hash")
        payload = {k: v for k, v in event.items() if k != "hash"}
        expected = hashlib.sha256(
            (previous + json.dumps(payload, sort_keys=True)).encode()
        ).hexdigest()
        if supplied != expected:            return False
        previous = supplied
    return True


def make_snapshot(nodes=None, **overrides):
    data = {
        "deal_id": "TEST-DEAL-001", "deal_version_id": "TEST-DEAL-001-V1",
        "snapshot_hash": "test-hash-v1", "policy_version": POLICY["version"],
        "required_node_types": [],
        "nodes": nodes if nodes is not None else [
            {"id": "TEST-ORIGIN", "type": "origin", "country": "US"},
            {"id": "TEST-DEST", "type": "destination", "country": "GB"},
        ],
    }
    data.update(overrides)
    return data


class GeographyScreeningReferenceTests(unittest.TestCase):
    def test_001_ir_destination_fails(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"d","type":"destination","country":"IR"}], deal_exclusions=["IR"])
        self.assertEqual(screen_deal(s, POLICY)["status"], "FAIL")

    def test_002_irn_origin_fails(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"IRN"},{"id":"d","type":"destination","country":"GB"}], deal_exclusions=["IR"])
        self.assertEqual(screen_deal(s, POLICY)["status"], "FAIL")

    def test_003_numeric_364_transit_fails(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"t","type":"transit","country":"364"},{"id":"d","type":"destination","country":"GB"}], deal_exclusions=["IR"])
        self.assertEqual(screen_deal(s, POLICY)["status"], "FAIL")

    def test_004_confirmed_alias_fails(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"d","type":"destination","country":"GB"},{"id":"w","type":"warehouse","country":"Иран"}], deal_exclusions=["IR"])
        self.assertEqual(screen_deal(s, POLICY)["status"], "FAIL")

    def test_005_ir_party_bank_carrier_end_user_fails(self):
        for kind in ("party", "bank", "carrier", "end_user"):
            with self.subTest(kind=kind):
                s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"d","type":"destination","country":"GB"},{"id":"x","type":kind,"country":"IR"}], deal_exclusions=["IR"])
                self.assertEqual(screen_deal(s, POLICY)["status"], "FAIL")

    def test_006_blocked_transit_fails(self):
        p = {"version": POLICY["version"], "countries": {**POLICY["countries"], "TR":"BLOCKED"}}
        s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"t","type":"transit","country":"TR"},{"id":"d","type":"destination","country":"GB"}])
        self.assertEqual(screen_deal(s, p)["status"], "FAIL")

    def test_007_not_approved_holds(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"FR"},{"id":"d","type":"destination","country":"GB"}])
        self.assertEqual(screen_deal(s, POLICY)["status"], "HOLD")

    def test_008_unknown_iso_holds(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"ZZ"},{"id":"d","type":"destination","country":"GB"}])
        self.assertEqual(screen_deal(s, POLICY)["status"], "HOLD")

    def test_009_ambiguous_alias_holds(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"US"},{"id":"d","type":"destination","country":"GB"},{"id":"x","type":"location","country":"Iranian Gulf"}])
        self.assertEqual(screen_deal(s, POLICY)["status"], "HOLD")

    def test_010_missing_required_transit_holds(self):
        self.assertEqual(screen_deal(make_snapshot(required_node_types=["transit"]), POLICY)["status"], "HOLD")

    def test_011_dependency_unavailable_holds(self):
        self.assertEqual(screen_deal(make_snapshot(), POLICY, dependency_error=True)["status"], "HOLD")

    def test_012_clearance_not_reusable_for_new_version(self):
        s = make_snapshot(); result = screen_deal(s, POLICY)
        newer = make_snapshot(deal_version_id="TEST-DEAL-001-V2", snapshot_hash="test-hash-v2")
        self.assertFalse(validate_clearance(result, newer, POLICY))

    def test_013_changed_snapshot_hash_invalidates(self):
        s = make_snapshot(); result = screen_deal(s, POLICY)
        self.assertFalse(validate_clearance(result, make_snapshot(snapshot_hash="changed"), POLICY))

    def test_014_expired_clearance_invalid(self):
        s = make_snapshot(); result = screen_deal(s, POLICY)
        result["valid_until"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        self.assertFalse(validate_clearance(result, s, POLICY))

    def test_015_all_approved_nodes_pass(self):
        s = make_snapshot(); result = screen_deal(s, POLICY)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(validate_clearance(result, s, POLICY))

    def test_016_caller_override_rejected(self):
        self.assertFalse(validate_request_payload({"requested_by":"TEST","allow_override":True}))
        self.assertFalse(validate_request_payload({"policy_version":"OVERRIDE"}))

    def test_017_idempotent_replay_returns_same_resource(self):
        ledger = IdempotencyLedger()
        first = ledger.submit("TEST-KEY", {"reason":"test"})
        second = ledger.submit("TEST-KEY", {"reason":"test"})
        self.assertEqual(first[1], second[1])
        self.assertEqual(second[0], "REPLAY")

    def test_018_block_survives_dependency_failure(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"IR"},{"id":"d","type":"destination","country":"GB"}], deal_exclusions=["IR"])
        self.assertEqual(screen_deal(s, POLICY, dependency_error=True)["status"], "FAIL")

    def test_019_duplicate_event_is_idempotent(self):
        ledger = IdempotencyLedger()
        a = ledger.submit("TEST-EVENT", {"version":"V1"})
        b = ledger.submit("TEST-EVENT", {"version":"V1"})
        self.assertEqual(a[1], b[1])
        self.assertEqual(b[0], "REPLAY")

    def test_020_audit_tampering_detected(self):
        events = seal_audit_events([{"actor":"TEST","action":"SCREEN","result":"PASS"}])
        self.assertTrue(audit_chain_valid(events))
        events[0]["result"] = "FAIL"
        self.assertFalse(audit_chain_valid(events))


    def test_021_ir_remains_in_shared_geography_registry(self):
        for value in ("IR", "IRN", "364", "Iran", "Иран"):
            with self.subTest(value=value):
                result = normalize_geo(value)
                self.assertEqual(result["code"], "IR")
                self.assertEqual(result["status"], "RESOLVED")

    def test_022_ir_without_deal_exclusion_uses_market_policy(self):
        s = make_snapshot([{"id":"o","type":"origin","country":"IR"},{"id":"d","type":"destination","country":"GB"}])
        result = screen_deal(s, POLICY)
        self.assertEqual(result["status"], "HOLD")
        self.assertNotIn("DEAL_SCOPE_GEO_EXCLUSION:o:IR", result["reason_codes"])

    def test_023_exclusion_is_isolated_to_one_deal(self):
        excluded = make_snapshot([{"id":"o","type":"origin","country":"IR"},{"id":"d","type":"destination","country":"GB"}], deal_exclusions=["IR"])
        independent_same_geo = make_snapshot(deal_id="TEST-DEAL-002", deal_version_id="TEST-DEAL-002-V1", nodes=[{"id":"o","type":"origin","country":"IR"},{"id":"d","type":"destination","country":"GB"}])
        independent_approved = make_snapshot(deal_id="TEST-DEAL-003", deal_version_id="TEST-DEAL-003-V1", nodes=[{"id":"o","type":"origin","country":"US"},{"id":"d","type":"destination","country":"GB"}])
        self.assertEqual(screen_deal(excluded, POLICY)["status"], "FAIL")
        self.assertEqual(screen_deal(independent_same_geo, POLICY)["status"], "HOLD")
        self.assertNotIn("DEAL_SCOPE_GEO_EXCLUSION:o:IR", screen_deal(independent_same_geo, POLICY)["reason_codes"])
        self.assertEqual(screen_deal(independent_approved, POLICY)["status"], "PASS")

    def test_024_deal_exclusion_is_version_bound(self):
        s = make_snapshot(deal_exclusions=["IR"])
        result = screen_deal(s, POLICY)
        self.assertEqual(result["status"], "PASS")
        newer = make_snapshot([{"id":"o","type":"origin","country":"IR"},{"id":"d","type":"destination","country":"GB"}], deal_version_id="TEST-DEAL-001-V2", snapshot_hash="test-hash-v2")
        self.assertEqual(screen_deal(newer, POLICY)["status"], "HOLD")
        self.assertFalse(validate_clearance(result, newer, POLICY))

    def test_025_unresolvable_deal_exclusion_fails_closed(self):
        s = make_snapshot(deal_exclusions=["UNKNOWN-GEO"])
        result = screen_deal(s, POLICY)
        self.assertEqual(result["status"], "HOLD")
        self.assertIn("DEAL_EXCLUSION_UNRESOLVED:UNKNOWN_GEO_IDENTIFIER", result["reason_codes"])

    def test_026_clearance_cannot_be_reused_across_deals(self):
        original = make_snapshot()
        result = screen_deal(original, POLICY)
        other_deal_same_version_and_hash = make_snapshot(
            deal_id="TEST-DEAL-OTHER",
            deal_version_id=original["deal_version_id"],
            snapshot_hash=original["snapshot_hash"],
        )
        self.assertFalse(validate_clearance(result, other_deal_same_version_and_hash, POLICY))



    def test_027_ir_can_be_approved_by_its_own_market_policy_without_deal_exclusion(self):
        policy = {
            "version": POLICY["version"],
            "countries": {**POLICY["countries"], "IR": "APPROVED"},
        }
        snapshot = make_snapshot([
            {"id": "o", "type": "origin", "country": "IR"},
            {"id": "d", "type": "destination", "country": "GB"},
        ])
        result = screen_deal(snapshot, policy)
        self.assertEqual(result["status"], "PASS")
        self.assertNotIn("DEAL_SCOPE_GEO_EXCLUSION:o:IR", result["reason_codes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)