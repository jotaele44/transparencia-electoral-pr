import unittest,tempfile,json,hashlib,sys,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from verify_rc27_extracted_members import verify_extracted
class ArchiveReadback(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);(self.p/"raw").mkdir()
  data=b"test";dig=hashlib.sha256(data).hexdigest()
  (self.p/"raw"/"fixture.bin").write_bytes(data)
  self.row={"id":"fixture","status":"ACQUIRED","path":"/tmp/fixture.bin","bytes":4,"sha256":dig}
  self.h={"sources":[self.row]}
  self.m={"counts":{"requested":1,"acquired":1,"failed":0,"blocked":0},"sources":[self.row]}
  (self.p/"source_manifest.json").write_text(json.dumps(self.m))
 def tearDown(self):self.tmp.cleanup()
 def test_pinned_law_identity_required(self):
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_mismatched_raw_hash_fails(self):
  (self.p/"raw"/"fixture.bin").write_bytes(b"bad!")
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_missing_original_fails(self):
  (self.p/"raw"/"fixture.bin").unlink()
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_unlisted_file_fails(self):
  (self.p/"raw"/"extra.bin").write_bytes(b"unused")
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_duplicate_id_fails(self):
  self.m["sources"].append(dict(self.row));self.m["counts"]["requested"]=2;self.m["counts"]["acquired"]=2
  (self.p/"source_manifest.json").write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_false_denominator_fails(self):
  self.m["counts"]["requested"]=2
  (self.p/"source_manifest.json").write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):verify_extracted(self.p,self.h)
 def test_runtime_receipt_stays_audit_only(self):
  x=json.loads((ROOT/"evidence/rc27_fresh_readback_20261202.json").read_text())
  self.assertEqual(x["archive"]["member_hashes_reverified"],14)
  self.assertEqual(x["archive"]["sha256"],"553be37c5b5931b1c0e6ff92c652d102c5527772aadf4a4dac32e429fccf95cf")
  self.assertFalse(x["archive"]["offdevice_restore_tested"])
  self.assertFalse(x["production_authorized"])
 def test_legal_date_conflict_not_autocertified(self):
  x=json.loads((ROOT/"evidence/rc27_fresh_readback_20261202.json").read_text())
  self.assertNotEqual(x["legal"]["civil_days_after_calculated"],x["legal"]["sutra_official_index_effective_date"])
  self.assertIn("OPEN",x["legal"]["legal_adjudication"])
  self.assertIsNone(x["unresolved"]["calendar_event_denominator"])
if __name__=="__main__":unittest.main()
