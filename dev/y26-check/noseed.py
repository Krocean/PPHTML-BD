"""noseed.py in.pptm out.pptm : the same file, only without the small picture that every page of a Mac begins with (kit/boot.js: __seed). For comparing."""
import re, sys, zipfile
a, b = sys.argv[1:3]; n = 0
with zipfile.ZipFile(a) as z, zipfile.ZipFile(b, 'w') as o:
    for i in z.infolist():
        d = z.read(i)
        if re.match(r'ppt/webextensions/webextension\d+\.xml$', i.filename):
            s = d.decode('utf-8'); s, k = re.subn(r'&lt;img id=\\&quot;__seed\\&quot;.*?&gt;', '', s, count=1); n += k; d = s.encode('utf-8')
        o.writestr(i, d, compress_type=i.compress_type)
print(n, 'small pictures taken out')
