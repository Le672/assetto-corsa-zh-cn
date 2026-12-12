import argparse, collections, ctypes, hashlib, html, json, pathlib, re
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
CORE='system/locales/'
LAUNCH='launcher/themes/default/js/'
HAN=re.compile(r'[\u3400-\u9fff]')
PAIR=re.compile(r'("(?:\\.|[^"\\])*")\s*:\s*("(?:\\.|[^"\\])*")')
ENTRY=re.compile(r'^(\s*)([^;#=\r\n][^=\r\n]*)=(.*)$')
SECTION=re.compile(r'^\s*\[([^\]]+)\]\s*$')
TOKEN=re.compile(r'%(?:\d+\$)?[-+0#]*(?:\d+|\*)?(?:\.(?:\d+|\*))?[a-zA-Z%]|\{(?:\d+|%\w+|[A-Za-z_]\w*)(?:[^{}\r\n]*)\}|</?[a-zA-Z][a-zA-Z0-9]*(?:\s+[^<>]*?)?\s*/?>')
TR={
 'Nurburgring GP Short':'纽博格林 GP 短赛道','Nurburgring GP':'纽博格林 GP',
 'Nurburgring Short':'纽博格林短赛道','Nurburgring':'纽博格林',
 'Vallelunga Club':'瓦莱伦加俱乐部赛道','Vallelunga':'瓦莱伦加',
 'Magione':'马焦内','Imola':'伊莫拉','Mugello':'穆杰洛','Monza':'蒙扎',
 'Monza 1966':'蒙扎（1966）','Spain':'西班牙','Spa Francorchamps':'斯帕-弗朗科尔尚',
 'Spa':'斯帕','Silverstone National':'银石国家赛道',
 'Silvestone National':'银石国家赛道','Silverstone International':'银石国际赛道',
 'Silverstone':'银石'
}
def tokens(s):
 def canon(t):
  return re.sub(r'\s+(/?>)$',r'\1',t).lower() if t.startswith('<') else t
 return sorted(canon(t) for t in TOKEN.findall(s))
def safe_relative(s):
 if not isinstance(s,str) or '\\' in s or ':' in s: raise ValueError(s)
 p=PurePosixPath(s)
 if p.is_absolute() or any(x=='..' for x in p.parts) or not p.parts: raise ValueError(s)
 return p
def display(s):
 try:
  api=ctypes.windll.kernel32.LCMapStringEx
  api.argtypes=[ctypes.c_wchar_p,ctypes.c_ulong,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_longlong]
  needed=api('zh-CN',0x02000000,s,-1,None,0,None,None,0)
  if not needed:return s
  buf=ctypes.create_unicode_buffer(needed)
  return buf.value if api('zh-CN',0x02000000,s,-1,buf,needed,None,None,0) else s
 except (AttributeError, OSError, ValueError):return s
def escape(s):
 return html.escape(s,quote=True).replace('&#x27;','&#39;')
def js_read(t):
 d={}; dup=0
 for k,v in PAIR.findall(t):
  try:k,v=json.loads(k),json.loads(v)
  except json.JSONDecodeError:continue
  if k in d:dup+=1
  d[k]=v
 return d,dup
def lines(t):return t.splitlines()
def ini_read(s):
 sec=''; d={}
 for line in lines(s):
  if m:=SECTION.match(line):sec=m[1];continue
  if m:=ENTRY.match(line):d[(sec,m[2].strip())]=m[3].strip()
 return d
def patch_ini(s, values):
 left=dict(values); changed=set(); cur=''; out=[]
 nl='\r\n' if '\r\n' in s else '\n'
 def finish(section):
  for (sec,k),v in list(left.items()):
   if sec==section:out.append(k+'='+v);del left[(sec,k)];changed.add((sec,k))
 for line in lines(s):
  if m:=SECTION.match(line):
   finish(cur);cur=m[1];out.append(line);continue
  if m:=ENTRY.match(line):
   k=(cur,m[2].strip())
   if k in changed:continue
   if k in left:
    out.append(m[1]+m[2]+'='+left.pop(k));changed.add(k);continue
  out.append(line)
 finish(cur)
 for sec in dict.fromkeys(a for a,b in left):
  if sec:out.extend(['','['+sec+']'])
  finish(sec)
 return nl.join(out)+nl
def career(s):
 s=' '.join(s.split())
 v=s.rsplit(' at ',1)
 if len(v)==2 and v[1] not in TR:return None
 track=TR[v[1]]+'｜' if len(v)==2 else ''
 c=v[0]
 m=re.match(r'Race weekend (\d+)L (.+)$',c,re.I)
 if m:return f'{track}{m[2]} 赛事周末（{m[1]} 圈）'
 for pat,label in [(r'Race (.+)','正赛'),(r'Time\s*Attack (.+)','计时挑战'),(r'Training with (.+)','训练'),(r'Testing (.+)','试车'),(r'BMW challenge (.+)','挑战赛'),(r'(.+) challenge','挑战赛'),(r'(.+) race','正赛')]:
  m=re.fullmatch(pat,c,re.I)
  if m:
   car=m[1]
   if c.lower().startswith('bmw challenge'):car='BMW '+car
   if car.lower()=='ultra-light':car='超轻量组'
   return f'{track}{car} {label}'
 if track:return track+c+' 挑战'
 return None
def table(s,trim=True):
 out={}
 for line in s.splitlines():
  if not line.strip():continue
  k,v=line.split('|',1);out[k]=v.strip() if trim else v
 return out
def raw_read(p):
 b=p.read_bytes()
 if b.startswith((b'\xff\xfe',b'\xfe\xff')):return b.decode('utf-16'),b
 for enc in ('utf-8-sig','cp1252','gb18030'):
  try:return b.decode(enc),b
  except UnicodeError:pass
 raise UnicodeError(str(p))
def encoded(text,original=None):
 bom=bool(original and original.startswith(b'\xef\xbb\xbf'))
 if original and original.startswith((b'\xff\xfe',b'\xfe\xff')):
  return text.encode('utf-16')
 if not original or b'\r\n' in original:text=text.replace('\r\n','\n').replace('\n','\r\n')
 return ((b'\xef\xbb\xbf' if bom else b'')+text.encode('utf-8'))
def launcher_css(source):
 marker='/* ACZH typography: simplified Chinese only */'
 if marker in source:return source
 selectors=[]
 for header,body in re.findall(r'([^{}]+)\{([^{}]*)\}',source,re.S):
  if not re.search(r'font-family\s*:\s*["\x27]?(?:Segoe UI|Arial)[^;}\r\n]*',body,re.I):continue
  h=re.sub(r'/\*.*?\*/','',header,flags=re.S).strip()
  for sel in h.split(','):
   sel=sel.strip()
   if not sel or sel.startswith(('@','html.language_')) or '%' in sel:continue
   if sel.startswith('html '):sel='html.language_chs '+sel[5:]
   elif sel=='html':sel='html.language_chs'
   else:sel='html.language_chs '+sel
   selectors.append(sel)
 family='"Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans SC", "DengXian", sans-serif'
 selectors+=['html.language_chs body','html.language_chs button','html.language_chs input','html.language_chs select','html.language_chs textarea','html.language_chs l18n']
 corrected=',\n'.join(dict.fromkeys(selectors))
 return source.rstrip()+'\n\n'+marker+'\n'+corrected+' {\n  font-family: '+family+';\n}\n'+(
 'html.language_chs l18n { letter-spacing: normal; }\n'
 'html.language_chs .panel.intro h1, html.language_chs .modalDialogOverlay .dialog .title {\n'
 '  font-weight: 500;\n'
 '}\n')
def track_strings(text,maps):
 seen={}; missed=[]
 pattern=re.compile(r'("(?:name|description)"\s*:\s*)("(?:\\.|[^"\\])*")')
 def fix(m):
  field=re.search(r'"(\w+)"',m[1])[1]
  if field in seen:return m[0]
  try:v=json.loads(m[2])
  except json.JSONDecodeError:return m[0]
  seen[field]=v
  zh=maps.get(field,{}).get(v.strip())
  if not zh:
   if v.strip() and not HAN.search(v):missed.append([field,v[:140]])
   return m[0]
  return m[1]+json.dumps(zh,ensure_ascii=False)
 return pattern.sub(fix,text),missed,seen

def scan_keys(where):
 found=collections.Counter()
 for f in where.rglob('*'):
  if f.suffix not in {'.html','.js'} or 'localization.' in f.name or f.stat().st_size>5_000_000:continue
  t=raw_read(f)[0]
  for m in re.finditer(r'<l18n\b([^>]*)\s*(?:/>|>(.*?)</l18n\s*>)',t,re.I|re.S):
   attrs,val=m.groups()
   a=re.search(r'\bt=["\x27]([^"\x27]+)["\x27]',attrs)
   k=html.unescape(a.group(1) if a else re.sub(r'<[^>]+>','',val or '')).strip()
   if k and len(k)<350 and re.search('[A-Za-z]',k) and not (k.startswith(('\"','\'','<','{','%')) or '{{' in k or '$.getl18n(' in k):found[k]+=1
  for m in re.finditer(r'\bgetl18n\(\s*([\"\x27])((?:\\.|[^\"\x27]){1,180})\1',t):
   k=m[2].strip()
   if re.search('[A-Za-z]',k) and not k.startswith(('<','{','"')):found[k]+=1
 return found
def racedb(p):
 return ini_read(raw_read(p)[0])
def digest(b):return hashlib.sha256(b).hexdigest()
def stage(root):
 d=json.loads((HERE/'terms.json').read_text(encoding='utf-8'))
 manifest={}; details={}; audit={'blocking':[],'launcher_review':[],'untranslated_special_event_titles':[],'untranslated_career':[],'placeholders_review':[]}
 def put(rel,t,base=None):
  src=root/safe_relative(rel); before=src.read_bytes() if src.is_file() else None
  b=encoded(t,base if base is not None else before)
  to=HERE/'payload'/safe_relative(rel);to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes(b)
  manifest[rel]={'original_sha256':digest(before) if before is not None else None,'payload_sha256':digest(b),'bytes':len(b)}
 def patch_native(rel, fixes, en=None):
  old,_=raw_read(root/rel); z=ini_read(old); new={k:display(v) for k,v in z.items() if display(v)!=v}
  for k,v in fixes.items():
   if k in z and tokens(z[k]) and tokens(z[k])!=tokens(v):
    audit['placeholders_review'].append([rel,k[1]]);continue
   new[k]=v
  t=patch_ini(old,new); a=ini_read(t)
  if en:
   missing=set(racedb(root/en))-set(a)
   if missing:audit['blocking'].append({'file':rel,'missing_keys':sorted(list(missing))})
  details[rel]={'entries':len(a),'edit_keys':len(new)}
  put(rel,t)
 def native_fixes(key,group):return {(group,k):v for k,v in table(d[key]).items()}
 patch_native(CORE+'chs.ini',native_fixes('hud','STRINGS'),CORE+'en.ini')
 patch_native(CORE+'launcher/chs.ini',native_fixes('controls','STRINGS'),CORE+'launcher/en.ini')
 setup=native_fixes('setup','SETUP')|native_fixes('tabs','TABS')
 for ax,name in {'LF':'左前','RF':'右前','LR':'左后','RR':'右后','HF':'前轴中置'}.items():
  for term,zh in {'DAMP_FAST_BUMP':'高速压缩阻尼','DAMP_BUMP':'低速压缩阻尼','DAMP_FAST_REBOUND':'高速回弹阻尼','DAMP_REBOUND':'低速回弹阻尼','BUMP_STOP_RATE':'缓冲块刚度','SPRING_RATE':'弹簧刚度','PROGRESSIVE_SPRING_RATE':'渐进弹簧刚度','ROD_LENGTH':'推杆长度','CAMBER':'外倾角','TOE_OUT':'前束角','PACKER_RANGE':'缓冲块间隙'}.items():
   k=term+'_'+ax
   if ('SETUP',k) in racedb(root/(CORE+'setup/chs.ini')):setup[('SETUP',k)]=name+zh
 for i in range(2,10):setup[('SETUP','WING_'+str(i))]='翼片 '+str(i)
 for i in range(9):setup[('SETUP','INTERNAL_GEAR_'+str(i))]='变速箱齿比选项 '+str(i)
 patch_native(CORE+'setup/chs.ini',setup,CORE+'setup/en.ini')
 rel=CORE+'launcher/career_chs.ini'; old=racedb(root/rel); source=racedb(root/(CORE+'launcher/career_en.ini')); changed={}
 for k,v in source.items():
  if k not in old or not old[k] or (k[1].endswith('_name') and not HAN.search(old[k])):
   t=career(v) if k[1].endswith('_name') else None
   if t:changed[k]=t
   elif k not in old or not old[k]:audit['untranslated_career'].append([k[1],v[:120]])
 patch_native(rel,changed,CORE+'launcher/career_en.ini')
 rel=CORE+'launcher/specialevents_chs.ini'
 sp=native_fixes('special','TEXT'); already=racedb(root/rel)
 for f in sorted((root/'content/specialevents').glob('*/event.ini')):
  k=('TEXT',f.parent.name.lower())
  if k not in sp and k not in already:audit['untranslated_special_event_titles'].append(k[1])
 patch_native(rel,sp)
 en=raw_read(root/(CORE+'setup/en.tag'))[0]
 source,_=raw_read(root/(CORE+'setup/chs.tag')); zh=display(source)
 terms={'前扰流器':'前分流器','后定风翼':'尾翼','定风翼':'翼片','差速器预设':'差速器预载','减震器':'减振器','减振器的快慢':'减振器的响应速度','悬挂系统':'悬架','限位块':'缓冲块'}
 for a,b in terms.items():zh=zh.replace(a,b)
 helptext=d.get('nativeHelp',{}).copy()
 corners={'LF':'左前','RF':'右前','LR':'左后','RR':'右后'}
 for corner,label in corners.items():
  for k,v in d.get('cornerHelp',{}).items():helptext[corner+'_'+k]=label+'：'+v
 def write_help(m):
  section=m[1]; key=section.removeprefix('HELP_')
  if key not in helptext:return m[0]
  line=helptext[key]; seg=[]
  while len(line)>25:
   cut=25
   if line[cut] in '，。；、！？：）〉」':cut+=1
   seg.append(line[:cut]);line=line[cut:]
  seg.append(line)
  return '['+section+']\n'+'\n'.join(seg)+'\n\n'
 zh=re.sub(r'(?ms)^\[(HELP_[A-Z0-9_]+)\][ \t]*\r?\n.*?(?=^\[|\Z)',write_help,zh)
 headers=lambda text:[x for x in lines(text) if SECTION.fullmatch(x)]
 if set(headers(zh))!=set(headers(en)):audit['blocking'].append('setup help section mismatch')
 details[CORE+'setup/chs.tag']={'sections': len(headers(zh)), 'rewritten': len(set(x.strip('[]').removeprefix('HELP_') for x in headers(zh)) & set(helptext))}
 put(CORE+'setup/chs.tag',zh)
 put(CORE+'help/chs.tag',d['help'])
 put(CORE+'showroom/chs.tag',d['show'])
 rel=LAUNCH+'ac.localization.chs.js'; raw,_=raw_read(root/rel)
 cur,dups=js_read(raw); en,_=js_read(raw_read(root/(LAUNCH+'ac.localization.en.js'))[0]); neutral,_=js_read(raw_read(root/(LAUNCH+'ac.localization.neutral.js'))[0])
 glossary={escape(k):v.strip() or ' ' for k,v in table(d['js'],False).items()}
 safe_ids={'$CarDesc_','nd','rd','st','th','$suffix_nd','$suffix_rd','$suffix_st','$suffix_th'}
 cur={k:display(v) for k,v in cur.items()}
 for k,v in glossary.items():
  base=cur.get(k,en.get(k,neutral.get(k,'')))
  if tokens(base) and tokens(base)!=tokens(v):audit['placeholders_review'].append([rel,k]);continue
  cur[k]=v
 found=scan_keys(root/'launcher/themes/default')
 for k in list(found)+list(en)+list(neutral):
  key=escape(html.unescape(k))
  if key in cur and (HAN.search(cur[key]) or key in safe_ids):continue
  normalized=' '.join(html.unescape(k).split())
  if normalized in {'ok cancel','None Points'}:continue  # parser aggregate from nested options, not a displayed key
  z=glossary.get(escape(normalized))
  if z and (not tokens(en.get(key,neutral.get(key,k))) or tokens(en.get(key,neutral.get(key,k)))==tokens(z)):
   cur[key]=z
  else:
   audit['launcher_review'].append(k)
 audit['launcher_review']=list(dict.fromkeys(audit['launcher_review']))
 string='var chs = '+json.dumps(cur,ensure_ascii=False,indent=2).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+';\n'
 details[rel]={'entries':len(cur),'duplicate_keys_removed':dups,'literal_keys_detected':len(found),'glossary_entries':len(glossary)}
 put(rel,string)
 cssrel='launcher/themes/default/css/ui.css'
 css,cb=raw_read(root/cssrel)
 c=launcher_css(css)
 details[cssrel]={'simplified_chinese_only':True,'css_overrides':c.count('html.language_chs ')}
 put(cssrel,c,cb)
 trackmaps={'name':table(d['trackNames']),'description':table(d['trackDesc'])}
 track_review=[]; tracks=0; unnamed=0
 for f in sorted((root/'content/tracks').rglob('ui_track.json')):
  raw,tb=raw_read(f); new,review,seen=track_strings(raw,trackmaps)
  if new!=raw:put(f.relative_to(root).as_posix(),new,tb);tracks+=1
  if review or 'name' not in seen:track_review.append([f.relative_to(root).as_posix(),review or [['name','could not parse']]])
 audit['track_ui_files_changed']=tracks
 audit['track_review']=track_review
 audit['car_biographies']=sum(1 for f in (root/'content/cars').rglob('ui_car.json'))
 audit.update({'scope':'Native launcher/game UI, controller configuration, setup, career and special event titles, in-game help and showroom help. No game install files changed.','details':details})
 (HERE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (HERE/'coverage.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
 return audit
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--source',required=True,type=Path)
 a=ap.parse_args()
 if not (a.source/'acs.exe').is_file():ap.error('Not an Assetto Corsa installation')
 v=stage(a.source.resolve())
 print(json.dumps(v,ensure_ascii=True))
 if v['blocking']:raise SystemExit(2)
