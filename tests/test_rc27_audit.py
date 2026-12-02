import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class RC27Certification(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.a=json.loads((ROOT/"certification/rc27_audit_only.json").read_text())
  cls.r=json.loads((ROOT/"evidence/rc27_fresh_readback_20261202.json").read_text())
 def test_no_unauthorized_release(self):
  self.assertEqual(self.a["classification"],"AUDIT_ONLY")
  self.assertFalse(self.a["certified"])
  self.assertFalse(self.a["production_authorized"])
  self.assertFalse(self.a["main_merge_authorized"])
 def test_archive_rehash_separate_from_source_authority(self):
  self.assertEqual(self.a["new_evidence"]["original_member_sha256s_reverified_in_current_session"],14)
  self.assertFalse(self.r["site_original_authority_independently_certified"])
  self.assertEqual(self.r["release_status"],"AUDIT_ONLY")
 def test_original_law_pdf_and_doc_both_distinct(self):
  self.assertTrue(self.a["new_evidence"]["original_ley39_pdf_reverified"])
  self.assertTrue(self.a["new_evidence"]["original_ley39_doc_reverified"])
  self.assertNotEqual(self.r["originals"]["ley39_pdf_sha256"],self.r["originals"]["ley39_doc_sha256"])
 def test_adjudication_not_assumed(self):
  self.assertEqual(self.a["new_evidence"]["law_effectivity_legal_certification"],"OPEN")
  self.assertNotEqual(self.a["new_evidence"]["official_index_date"],self.a["new_evidence"]["computed_candidate_date"])
 def test_missing_full_calendar_denominators(self):
  self.assertIsNone(self.a["missing"]["calendar_event_denominator"])
  self.assertIsNone(self.a["missing"]["amendment_denominator"])
 def test_external_qa_and_restore_not_certified(self):
  self.assertEqual(self.a["verification"]["independent_legal_security_privacy_evidence_QA"],"NOT_PERFORMED")
  self.assertEqual(self.a["new_evidence"]["offdevice_restore"],"NOT_TESTED")
  self.assertTrue(self.a["verification"]["schema_candidate_not_approved"])
 def test_safety_and_rollback(self):
  self.assertTrue(all(v==0 for v in self.a["safety"].values()))
  self.assertTrue(self.a["rollback"]["explicit_authorization_required"])
if __name__=="__main__":unittest.main()
