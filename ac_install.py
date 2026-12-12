import argparse, hashlib, json, os, pathlib, re, subprocess, tempfile, uuid
from datetime import datetime
from pathlib import Path
from ac_builder import safe_relative
HERE=Path(__file__).resolve().parent
ALLOWED=re.compile(r'(?:system/locales/(?:[^/]+/)?chs\.(?:ini|tag)|system/locales/launcher/(?:career|specialevents)_chs\.ini|launcher/themes/default/(?:js/ac\.localization\.chs\.js|css/ui\.css)|content/tracks/(?:[A-Za-z0-9_. -]+/){2,5}ui_track\.json)\Z')
def safe(root,relative):
 p=root/safe_relative(relative)
 for part in (p,*p.parents):
  if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()):raise ValueError(f'Linked path is not allowed: {part}')
 if not p.is_relative_to(root) or p.resolve()!=p.absolute():raise ValueError(f'Path escapes root: {relative}')
 return p
def sha(p):
 try:
  with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 except FileNotFoundError:return None
def replace(dst,data):
 if not dst.parent.is_dir():raise ValueError(f'Missing resource folder: {dst.parent}')
 fd,name=tempfile.mkstemp(prefix='.aczh-',dir=dst.parent)
 try:
  with os.fdopen(fd,'wb') as f:
   f.write(data);f.flush();os.fsync(f.fileno())
  os.replace(name,dst)
 finally:
  if os.path.exists(name):os.unlink(name)
def require_closed():
 if os.name!='nt':return
 output=subprocess.check_output(['tasklist.exe','/FO','CSV','/NH'],creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),errors='replace')
 if re.search(r'^"(?:AssettoCorsa|acs|acs_x86|acShowroom)\.exe"',output,re.I|re.M):
  raise RuntimeError('请先退出原版启动器及赛道程序。')
def target_check(root):
 if not (root/'acs.exe').is_file() or not (root/'system/locales/en.ini').is_file():
  raise ValueError('该目录不像神力科莎的安装目录。')
def manifest_rows(root,pack,force_restore=False):
 m=json.loads((pack/'manifest.json').read_text(encoding='utf-8-sig'))
 if not m:raise ValueError('汉化清单为空，请先构建。')
 rows=[]
 for rel,v in sorted(m.items()):
  if not ALLOWED.fullmatch(rel):raise ValueError(f'拒绝写入非汉化资源：{rel}')
  before,want=v['original_sha256'],v['payload_sha256']
  fp=safe(root,rel); new=safe(pack,'payload/'+rel)
  if sha(new)!=want:raise ValueError(f'汉化资源校验失败：{rel}')
  actual=sha(fp)
  if actual==want:continue
  if before!=actual:raise ValueError(f'文件已被其他模组或 Steam 改过，未覆盖：{rel}')
  rows.append({'rel':rel,'before':before,'want':want})
 return rows
def rollback(root,pack,backup,check_closed=True):
 if check_closed:require_closed()
 if not re.fullmatch(r'[0-9]{8}-[0-9]{6}-[a-f0-9]{8}',backup):raise ValueError('备份编号无效。')
 folder=safe(pack,'backups/'+backup)
 d=json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
 if d['root']!=str(root):raise ValueError('这份备份属于另一个游戏目录。')
 rows=d['entries']
 for row in rows:
  rel=row['rel']
  if not ALLOWED.fullmatch(rel):raise ValueError(rel)
  now=sha(safe(root,rel))
  if now not in (row['before'],row['want']):raise ValueError(f'文件已被其他程序更改，未回滚：{rel}')
  if row['before'] and sha(safe(folder,'original/'+rel))!=row['before']:raise ValueError(f'备份校验失败：{rel}')
 for row in rows:
  rel=row['rel']; dest=safe(root,rel)
  if sha(dest)==row['before']:continue
  if row['before']:replace(dest,safe(folder,'original/'+rel).read_bytes())
  else:dest.unlink()
  if sha(dest)!=row['before']:raise ValueError(f'回滚校验失败：{rel}')
 return len(rows)
def install(root,pack,check_closed=True):
 if check_closed:require_closed()
 rows=manifest_rows(root,pack)
 if not rows:return None
 backup=datetime.now().strftime('%Y%m%d-%H%M%S-')+uuid.uuid4().hex[:8]
 folder=safe(pack,'backups/'+backup);folder.mkdir(parents=True,exist_ok=False)
 for row in rows:
  rel=row['rel']; dest=safe(root,rel)
  if sha(dest)!=row['before']:raise ValueError(f'预检后资源发生变化：{rel}')
  if row['before']:
   q=safe(folder,'original/'+rel);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(dest.read_bytes())
   if sha(q)!=row['before']:raise ValueError(f'原文件备份校验失败：{rel}')
 (folder/'receipt.json').write_text(json.dumps({'root':str(root),'entries':rows},ensure_ascii=False,indent=2),encoding='utf-8')
 try:
  for row in rows:
   rel=row['rel'];dest=safe(root,rel)
   if sha(dest)!=row['before']:raise ValueError(f'写入前资源发生变化：{rel}')
   replace(dest,safe(pack,'payload/'+rel).read_bytes())
   if sha(dest)!=row['want']:raise ValueError(f'安装后资源校验失败：{rel}')
 except (OSError,ValueError) as e:
  try:rollback(root,pack,backup,check_closed=False)
  except Exception as restore:raise RuntimeError(f'安装中断，且自动回滚需要检查。备份编号：{backup}。{restore}') from e
  raise RuntimeError(f'安装中断，已回滚。备份编号：{backup}。{e}') from e
 return backup
def main():
 parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['preview','install','rollback']);parser.add_argument('--game',required=True,type=Path);parser.add_argument('--backup')
 args=parser.parse_args()
 root=args.game.absolute()
 try:
  target_check(root)
  if args.mode=='preview':
   rows=manifest_rows(root,HERE);print(f'校验通过：{len(rows)} 个资源待安装，游戏未改动。')
  elif args.mode=='install':
   code=install(root,HERE)
   print(f'安装并校验完成。备份编号：{code}' if code else '文件已是当前版本，无需重复安装。')
  elif args.mode=='rollback':
   print(f'回滚并校验完成：{rollback(root,HERE,args.backup or "")} 个资源。')
 except (OSError,ValueError,RuntimeError) as e:
  parser.exit(2,str(e)+'\n')
if __name__=='__main__':main()
