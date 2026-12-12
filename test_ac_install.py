import tempfile,unittest,json,hashlib
from pathlib import Path
import ac_install as a
H=lambda s: hashlib.sha256(s).hexdigest()
class Install(unittest.TestCase):
 def test_transaction_and_rollback(self):
  with tempfile.TemporaryDirectory() as t:
   r=Path(t).resolve()/'game';p=Path(t).resolve()/'pack'
   rel='system/locales/chs.ini'; new='system/locales/showroom/chs.tag'
   orig=b'before'; want=b'after'; add=b'help'
   (r/rel).parent.mkdir(parents=True);(r/new).parent.mkdir(parents=True)
   (r/rel).write_bytes(orig)
   (p/'payload'/rel).parent.mkdir(parents=True);(p/'payload'/new).parent.mkdir(parents=True)
   (p/'payload'/rel).write_bytes(want);(p/'payload'/new).write_bytes(add)
   (p/'manifest.json').write_text(json.dumps({rel:{'original_sha256':H(orig),'payload_sha256':H(want)},new:{'original_sha256':None,'payload_sha256':H(add)}}))
   self.assertEqual(len(a.manifest_rows(r,p)),2)
   code=a.install(r,p,check_closed=False)
   self.assertEqual((r/rel).read_bytes(),want)
   self.assertEqual((r/new).read_bytes(),add)
   self.assertIsNone(a.install(r,p,check_closed=False))
   (r/rel).write_bytes(b'other mod')
   with self.assertRaises(ValueError):a.rollback(r,p,code,check_closed=False)
   self.assertEqual((r/new).read_bytes(),add)
   (r/rel).write_bytes(want)
   self.assertEqual(a.rollback(r,p,code,check_closed=False),2)
   self.assertEqual((r/rel).read_bytes(),orig)
   self.assertFalse((r/new).exists())
   (r/rel).write_bytes(b'other mod')
   with self.assertRaises(ValueError):a.install(r,p,check_closed=False)
if __name__=='__main__':unittest.main()
