import json,unittest
from bio_stage import replace_description
class BioStage(unittest.TestCase):
 def test_preserve_fields_and_paragraph_markup(self):
  s=b'\xef\xbb\xbf{\r\n  "name":"Ferrari 488 GT3", "description":"Starting<br><br>Text", "specs":{"power":"500hp"}, "tags":["GT3"]\r\n}\r\n'
  out=replace_description(s,'起步<br><br>动力')
  self.assertTrue(out.startswith(b'\xef\xbb\xbf'))
  self.assertEqual(json.loads(out.decode('utf-8-sig'))['name'],'Ferrari 488 GT3')
  self.assertEqual(json.loads(out.decode('utf-8-sig'))['specs'],{"power":"500hp"})
  self.assertIn(b'"tags":["GT3"]',out)
  self.assertEqual(json.loads(out.decode('utf-8-sig'))['description'],'起步<br><br>动力')
 def test_refuse_missing_or_duplicate_and_scripts(self):
  for s,v in [(b'{"name":"A"}','简介'),(b'{"description":"A","description":"B"}','简介'),(b'{"description":"A"}','<script>简介</script>'),(b'{"description":"A"}','English only')]:
   with self.assertRaises(ValueError):replace_description(s,v)
 def test_build_new_manifest_and_extend_allowlist(self):
  import tempfile,pathlib,hashlib
  from bio_stage import build
  with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as tmp:
   r=pathlib.Path(tmp).resolve();g=r/'game';v2=r/'v2';out=r/'v3'
   rel='content/cars/example/ui/ui_car.json'; (g/rel).parent.mkdir(parents=True)
   (g/rel).write_text('{"name":"Model X","description":"A racing car."}',encoding='utf-8')
   (v2/'payload').mkdir(parents=True);(v2/'manifest.json').write_text('{}',encoding='utf-8')
   for n in ('Preview.cmd','Install.cmd','Rollback.cmd','ac_builder.py'):(v2/n).write_text('',encoding='utf-8')
   (v2/'ac_install.py').write_text(r'ALLOWED = "(system/locales/|content/tracks/(?:[A-Za-z0-9_. -]+/){2,5}ui_track\.json)"',encoding='utf-8')
   with self.assertRaises(ValueError):build(g,v2,{},[],out)
   with self.assertRaises(ValueError):build(g,v2,{rel:'专为赛道打造的赛车。'},['unresolved'],out)
   build(g,v2,{rel:'专为赛道打造的赛车。'},[],out)
   file=(out/'payload'/rel)
   m=json.loads((out/'manifest.json').read_text(encoding='utf-8'))
   self.assertEqual(m[rel]['payload_sha256'],hashlib.sha256(file.read_bytes()).hexdigest())
   self.assertIn('content/cars/',(out/'ac_install.py').read_text())
if __name__=='__main__':unittest.main()
