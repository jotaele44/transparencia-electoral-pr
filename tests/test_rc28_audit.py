import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class RC28Audit(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((ROOT/"certification/rc28_audit_only.json").read_text())
 def test_release_blocked(self):
  self.assertEqual(self.d["status"],"AUDIT_ONLY")
  self.assertFalse(self.d["certified"])
  self.assertFalse(self.d["production_authorized"])
  self.assertFalse(self.d["main_merge_authorized"])
 def test_archive_count_closure(self):
  a=self.d["archive"]
  self.assertEqual(a["originals_requested"],a["originals_verified"]+a["failed_acquisitions"])
  self.assertEqual(a["originals_verified"],14)
  self.assertEqual(a["unlisted_members"],0)
  self.assertEqual(a["library_roundtrip_readback"],"PASS")
  self.assertEqual(a["independent_disaster_recovery_site"],"NOT_CERTIFIED")
  self.assertEqual(a["offdevice_independent_restore"],"NOT_CERTIFIED")
 def test_hash_not_legal_source_cert(self):
  a=self.d["archive"]
  self.assertEqual(len(a["source_zip_sha256"]),64)
  self.assertEqual(a["original_evidence_signature_verification"],"NOT_PERFORMED")
 def test_frozen_contract_pins(self):
  h=self.d["hub_contract"]
  self.assertEqual(len(h["candidate_observation_schema_sha256"]),64)
  self.assertEqual(len(h["exact_head"]),40)
  self.assertFalse(h["actual_release_authorized"])
  self.assertEqual(h["actual_federation_live_consumers"],"NOT_TESTED")
  self.assertFalse(h["hub_main_modified"])
 def test_municipality_not_coordinate_identity(self):
  h=self.d["hub_contract"]
  self.assertEqual(h["no_synthetic_point_geometry"],"PASS")
  self.assertEqual(h["negative_location_cases"],"PASS")
 def test_primary_source_and_legal_gates(self):
  self.assertIsNone(self.d["source_open"]["event_denominator"])
  self.assertIsNone(self.d["source_open"]["amendment_denominator"])
  self.assertEqual(self.d["source_open"]["original_OSIPE_test_report"],"NOT_RECOVERED")
  self.assertEqual(self.d["source_open"]["law39_2026_04_08_vs_04_09"],"UNRESOLVED_LEGAL_INTERPRETATION")
 def test_no_independent_qa(self):
  self.assertTrue(all(v=="NOT_PERFORMED" for k,v in self.d["independent_QA"].items() if k!="release_reviewer_independence"))
 def test_no_prod_or_main(self):
  self.assertTrue(all(v==0 for v in self.d["safety"].values()))
  self.assertTrue(self.d["rollback"]["authorization_required"])
if __name__=="__main__":unittest.main()
