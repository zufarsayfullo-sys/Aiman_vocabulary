import json, pathlib, time
from gtts import gTTS
from mutagen.mp3 import MP3
import unicodedata
root=pathlib.Path(__file__).resolve().parent
out=root/'audio'; out.mkdir(exist_ok=True)
words=sorted({unicodedata.normalize('NFC',w['ko']) for l in json.loads((root/'words.json').read_text(encoding='utf-8')) for w in l['words']})
def valid(p):
    try: return MP3(p).info.length>0
    except Exception: return False
failed=[]
for i,w in enumerate(words,1):
    p=out/('-'.join(format(ord(c),'x') for c in w)+'.mp3')
    if not valid(p):
        tmp=p.with_suffix('.tmp')
        for attempt in range(3):
            try:
                gTTS(w,lang='ko',timeout=20).save(str(tmp))
                if not valid(tmp): raise ValueError('Invalid MP3')
                tmp.replace(p); break
            except Exception as e:
                print(w,e); time.sleep(2**attempt)
        if not valid(p): failed.append(w)
        tmp.unlink(missing_ok=True)
    print(f'{i}/{len(words)} {w}',flush=True)
if failed: raise SystemExit(f'Missing audio: {failed}. Run again before deploying.')
print('All MP3 files generated and validated.')
