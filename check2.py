import json, base64, re, difflib
from faster_whisper import WhisperModel
exp = {x['id']: x for x in json.load(open('expected.json'))}
import sys
SH, N = int(sys.argv[1]), int(sys.argv[2])
cands = json.load(open('cands.json'))[SH::N]
NUM = {'1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine','10':'ten'}
def norm(t):
    t = t.lower().replace('’', "'"); t = re.sub(r"[^a-z0-9' ]+", ' ', t)
    return ' '.join(NUM.get(x, x) for x in t.split())
def score(a, b):
    a, b = norm(a), norm(b)
    return difflib.SequenceMatcher(None, a.split(), b.split()).ratio() if (' ' in a or ' ' in b) else difflib.SequenceMatcher(None, a, b).ratio()
model = WhisperModel('medium.en', device='cpu', compute_type='int8')
out = []
for c in cands:
    open('x.mp3', 'wb').write(base64.b64decode(c['b64']))
    segs, _ = model.transcribe('x.mp3', language='en', beam_size=5)
    heard = ' '.join(s.text.strip() for s in segs).strip()
    out.append({'id': c['id'], 'v': c['v'], 'heard': heard, 'score': round(score(exp[c['id']]['text'], heard), 3)})
json.dump(out, open(f'result-cands-{SH}.json', 'w'), ensure_ascii=False, indent=0)
