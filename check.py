import json, base64, os, re, sys, difflib
from faster_whisper import WhisperModel
items = json.load(open('expected.json'))
os.makedirs('clips', exist_ok=True)
cache = {}
def audio(sec):
    if sec not in cache: cache[sec] = json.load(open(f'site/english/aud/s{sec}.json'))
    return cache[sec]
NUM = {'1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine','10':'ten'}
def norm(t):
    t = t.lower().replace('’', "'")
    t = re.sub(r"[^a-z0-9' ]+", ' ', t)
    w = [NUM.get(x, x) for x in t.split()]
    return ' '.join(w)
def score(a, b):
    return difflib.SequenceMatcher(None, norm(a).split(), norm(b).split()).ratio() if ' ' in norm(a) or ' ' in norm(b) else difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()
size = sys.argv[1] if len(sys.argv) > 1 else 'base.en'
only = set(json.load(open(sys.argv[2]))) if len(sys.argv) > 2 else None
model = WhisperModel(size, device='cpu', compute_type='int8')
out = []
for it in items:
    if only is not None and it['id'] not in only: continue
    A = audio(it['sec'])
    b64 = A['s'][it['key']] if it['kind'] == 's' else A['w'][it['key']]
    p = 'clips/x.mp3'; open(p, 'wb').write(base64.b64decode(b64))
    segs, _ = model.transcribe(p, language='en', beam_size=5, vad_filter=False, initial_prompt=None)
    heard = ' '.join(s.text.strip() for s in segs).strip()
    sc = score(it['text'], heard)
    out.append({'id': it['id'], 'text': it['text'], 'heard': heard, 'score': round(sc, 3)})
json.dump(out, open(f'result-{size}.json', 'w'), ensure_ascii=False, indent=0)
bad = [o for o in out if o['score'] < 0.8]
print(size, 'checked', len(out), 'suspicious', len(bad))
json.dump([o['id'] for o in bad], open(f'bad-{size}.json', 'w'))
