"""patch.py make old.pptm new.pptm out.json.gz | patch.py use old.pptm patch.json.gz new.pptm : a new version of the deck as its difference to an older one (the scripts change, the films and pictures stay: some hundred KB instead of 93 MB)."""
import gzip, hashlib, json, re, sys, zipfile
CUT = re.compile(r'(?<=/script&gt;)|(?<=/i&gt;)')
def parts(b): return CUT.split(b.decode('utf-8'))
def look(p): z = zipfile.ZipFile(p); return z, {i.filename: i for i in z.infolist()}
if sys.argv[1] == 'make':
    a, ia = look(sys.argv[2]); b, ib = look(sys.argv[3]); out = {'order': list(ib), 'new': {}, 'sum': {}}
    for n in ib:
        d = b.read(n)
        if n in ia and a.read(n) == d: continue
        out['sum'][n] = hashlib.sha256(d).hexdigest()
        if n in ia and n.endswith('.xml'):
            old = {}; [old.setdefault(s, i) for i, s in enumerate(parts(a.read(n)))]; out['new'][n] = [old.get(s, s) for s in parts(d)]
        else: out['new'][n] = {'b64': __import__('base64').b64encode(d).decode()}
    with gzip.open(sys.argv[4], 'wt', encoding='utf-8', compresslevel=9) as f: json.dump(out, f, ensure_ascii=False)
    print(len(out['new']), 'of', len(ib), 'parts differ;', __import__('os').path.getsize(sys.argv[4]) // 1024, 'KB')
else:
    a, ia = look(sys.argv[2]); q = json.load(gzip.open(sys.argv[3], 'rt', encoding='utf-8'))
    with zipfile.ZipFile(sys.argv[4], 'w') as o:
        for n in q['order']:
            x = q['new'].get(n); i = ia.get(n)
            if x is None: d = a.read(n)
            elif isinstance(x, dict): d = __import__('base64').b64decode(x['b64'])
            else: old = parts(a.read(n)); d = ''.join(old[s] if isinstance(s, int) else s for s in x).encode('utf-8')
            if n in q['sum'] and hashlib.sha256(d).hexdigest() != q['sum'][n]: sys.exit('not the same: ' + n)
            o.writestr(i or n, d, compress_type=i.compress_type if i else zipfile.ZIP_DEFLATED)
    print('made', sys.argv[4])
