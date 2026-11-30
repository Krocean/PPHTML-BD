"""Write nav-2.html .. nav-5.html: pages that move the slide show through the Agave bridge by themselves."""
from pathlib import Path

here = Path(__file__).parent
nav = (here / 'agave-nav.js').read_text(encoding='utf-8')
PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Agave slide %(n)d</title>
<style>html,body{margin:0;background:%(bg)s;color:#fff;font:600 22px/1.35 ui-monospace,Menlo,monospace}
#big{position:absolute;left:40px;top:30px;font-size:120px;line-height:1}#what{position:absolute;left:44px;top:170px;font-size:30px}
#log{position:absolute;left:44px;top:230px;right:40px;bottom:20px;white-space:pre-wrap;overflow:hidden;font-size:17px;color:#fde68a}
#btn{position:absolute;right:40px;top:30px;width:330px;height:120px;font:inherit;font-size:34px;border:0;border-radius:16px;background:#fff;color:#111}</style>
</head><body><div id="big">SLIDE %(n)d</div><div id="what">%(what)s</div><button id="btn">%(label)s</button><div id="log"></div>
<script>%(nav)s
(function(){var K="agaveLab.v1",el=document.getElementById("log");
function all(){try{return JSON.parse(localStorage.getItem(K)||"[]");}catch(e){return [];}}
function log(s){var a=all();a.push(new Date().toISOString().slice(11,19)+" s%(n)d "+s);a=a.slice(-60);try{localStorage.setItem(K,JSON.stringify(a));}catch(e){}el.textContent=a.slice(-24).join("\\n");}
el.textContent=all().slice(-24).join("\\n");
log("loaded; agaveNav "+(agaveNav?"ready":"null")+"; OSF "+typeof window.OSF);
function act(how){if(!agaveNav){log(how+": no bridge");return;}try{%(call)s}catch(e){log(how+": threw "+e);}}
window.OSF&&OSF.ScriptMessaging&&(function(sm){var f=sm.agaveHostCallback;sm.agaveHostCallback=function(id,p){log("reply "+id.slice(-3)+" "+JSON.stringify(p).slice(0,120));return f.apply(this,arguments);};})(OSF.ScriptMessaging);
document.getElementById("btn").addEventListener("click",function(){act("click");});
%(auto)s})();</script></body></html>"""
pages = {
    2: ('#14532d', 'auto: next in 6 s (expect slide 3)', 'click: next', 'agaveNav.next(function(s,p){log(how+" next status "+s);});log(how+" next sent");', 'setTimeout(function(){act("timer");},6000);'),
    3: ('#1e3a8a', 'auto: go to slide 5 in 6 s', 'click: slide 5', 'agaveNav.gotoSlide(5,function(s,p){log(how+" goto5 status "+s);});log(how+" goto5 sent");', 'setTimeout(function(){act("timer");},6000);'),
    4: ('#7f1d1d', 'should be skipped (slide 3 jumps to 5)', 'click: next', 'agaveNav.next(function(s,p){log(how+" next status "+s);});log(how+" next sent");', ''),
    5: ('#581c87', 'auto: previous in 6 s (expect slide 4)', 'click: previous', 'agaveNav.prev(function(s,p){log(how+" prev status "+s);});log(how+" prev sent");', 'setTimeout(function(){act("timer");},6000);'),
}
for n, (bg, what, label, call, auto) in pages.items():
    (here / f'nav-{n}.html').write_text(PAGE % {'n': n, 'bg': bg, 'what': what, 'label': label, 'nav': nav, 'call': call, 'auto': auto},
                                        encoding='utf-8')
print('written')
