from __future__ import annotations
import argparse, hashlib, json, pathlib, re, shutil
from pathlib import PurePosixPath
BINARY=re.compile(r'"description"\s*:\s*("(?:\\.|[^"\\])*")',re.S)
PATH=re.compile(r'content/cars/[A-Za-z0-9_. -]+/ui/ui_car\.json\Z')
TAGS=re.compile(r'<[^<>]*>')
def read(b):
 for enc in ('utf-8-sig','cp1252','latin-1'):
  try:return b.decode(enc)
  except UnicodeDecodeError:continue
 raise UnicodeError
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
def replace_description(b,zh):
 text=read(b)
 orig=json.loads(text,strict=False)
 if not isinstance(orig.get('description'),str):raise ValueError('No original description')
 matches=list(BINARY.finditer(text))
 if len(matches)!=1:raise ValueError('Expected exactly one description field')
 m=matches[0]
 if json.loads(m[1],strict=False)!=orig['description']:raise ValueError('Description token mismatch')
 if not re.search('[\u3400-\u9fff]',zh):raise ValueError('No Chinese in proposed translation')
 if any(not re.fullmatch(r'</?br\s*/?>',t,re.I) for t in TAGS.findall(zh)):raise ValueError('Unexpected HTML in translation')
 updated=text[:m.start(1)]+json.dumps(zh,ensure_ascii=False)+text[m.end(1):]
 test=json.loads(updated,strict=False)
 if test.pop('description')!=zh:raise ValueError('Replacement cannot be read')
 orig.pop('description')
 if test!=orig:raise ValueError('Non-display metadata changed')
 return (b'\xef\xbb\xbf' if b.startswith(b'\xef\xbb\xbf') else b'')+updated.encode('utf-8')
def build(game,v2,bios,review,dst):
 game=game.resolve(strict=True);v2=v2.resolve(strict=True);dst=dst.absolute()
 if dst.exists():raise ValueError('New package directory already exists')
 if not dst.parent.is_dir() or dst.parent.resolve()!=dst.parent:raise ValueError('Invalid destination parent')
 files=sorted((game/'content/cars').rglob('ui_car.json'))
 actual={f.relative_to(game).as_posix():f for f in files}
 if set(actual)!=set(bios):raise ValueError('All original vehicle entries are required')
 if review:raise ValueError(f'Unresolved translation flags: {len(review)}')
 manifest=json.loads((v2/'manifest.json').read_text(encoding='utf-8-sig'))
 prepared={}
 for rel, z in sorted(bios.items()):
  if not PATH.fullmatch(rel): raise ValueError(f'Unexpected metadata path: {rel}')
  file=actual[rel]
  if not file.resolve().is_relative_to(game) or file.is_symlink():raise ValueError('Invalid car path')
  orig=file.read_bytes();bb=replace_description(orig,z);prepared[rel]=bb
  manifest[rel]={'original_sha256':hash_bytes(orig),'payload_sha256':hash_bytes(bb),'bytes':len(bb)}
 for rel,item in manifest.items():
  if rel not in prepared:
   pp=PurePosixPath(rel)
   if pp.is_absolute() or '..' in pp.parts or '\\' in rel:raise ValueError('Invalid v2 manifest')
   prior=v2/'payload'/pp
   if hash_bytes(prior.read_bytes())!=item['payload_sha256']:raise ValueError('V2 verification failed')
 dst.mkdir()
 for name in ('ac_install.py','Preview.cmd','Install.cmd','Rollback.cmd'):
  shutil.copyfile(v2/name,dst/name)
 install=(dst/'ac_install.py').read_text(encoding='utf-8')
 old='|content/tracks/(?:[A-Za-z0-9_. -]+/){2,5}ui_track\\.json)'
 new='|content/tracks/(?:[A-Za-z0-9_. -]+/){2,5}ui_track\\.json|content/cars/[A-Za-z0-9_. -]+/ui/ui_car\\.json)'
 if old not in install:raise ValueError('Unexpected installer source version')
 (dst/'ac_install.py').write_text(install.replace(old,new,1),encoding='utf-8')
 shutil.copyfile(v2/'ac_builder.py',dst/'ac_builder.py')
 for rel,item in manifest.items():
  to=dst/'payload'/PurePosixPath(rel);to.parent.mkdir(parents=True,exist_ok=True)
  if rel in prepared:to.write_bytes(prepared[rel])
  else:shutil.copyfile(v2/'payload'/PurePosixPath(rel),to)
  if hash_bytes(to.read_bytes())!=item['payload_sha256']:raise ValueError('Built payload verification failed')
 (dst/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (dst/'coverage-cars.json').write_text(json.dumps({'cars':len(prepared),'unresolved_flags':len(review)},ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'Verified {len(prepared)} car descriptions; {len(manifest)} resources total.')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('game','v2','bios','review','dst'):p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args()
 build(a.game,a.v2,json.loads(a.bios.read_text(encoding='utf-8-sig')),json.loads(a.review.read_text(encoding='utf-8-sig')),a.dst)
