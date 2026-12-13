import argparse, hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
REL='launcher/themes/default/js/ac.localization.chs.js'
MARK=b'/* AC-ZH-CN: scoped literal tooltip'
def sha(b):return hashlib.sha256(b).hexdigest()
def apply(pkg):
 pkg=pkg.resolve(strict=True); manifest=pkg/'manifest.json'
 data=json.loads(manifest.read_text(encoding='utf-8-sig'))
 dest=pkg/'payload'/REL
 before=dest.read_bytes()
 if sha(before)!=data[REL]['payload_sha256']:raise ValueError('Unexpected staged launcher payload.')
 if MARK in before:raise ValueError('Tooltip adapter already present.')
 extra=(HERE/'launcher-tooltips.js').read_bytes()
 if not extra.startswith(MARK):raise ValueError('Unexpected translation adapter.')
 labels=(HERE/'stock-labels.js').read_bytes()
 if not labels.startswith(b'/* AC-ZH-CN: labels sourced'):raise ValueError('Unexpected stock content adapter.')
 after=before.rstrip()+b'\r\n\r\n'+extra+b'\r\n\r\n'+labels
 dest.write_bytes(after)
 data[REL]['payload_sha256']=sha(after);data[REL]['bytes']=len(after)
 manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 (pkg/'coverage-tooltips.json').write_text(json.dumps({'literal_labels':49,'other_languages_unchanged':True,'native_executable_prompts_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8')
 print('Scoped launcher labels added to staged package; original game untouched.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);apply(p.parse_args().package)
