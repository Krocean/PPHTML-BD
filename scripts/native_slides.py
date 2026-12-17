"""Embed self-contained HTML in PowerPoint's Microsoft 365 interactive content blocks.

The webextension part follows MS-OWEXML. The Microsoft catalog ID and the
JSON-string-valued contentBlockHtml setting were observed in the author's
published PowerPoint-generated example (September 2026), not a public
authoring API. Only the format was inspected, no sample content is included.
https://flowaltdelete.ca/2026/09/09/powerpoint-interactive-slides-skill-first-look/
https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint
"""

import argparse
import base64
import html as html_text
import json
import os
import posixpath
import re
import shutil
import sys
import tempfile
import uuid
from collections.abc import Mapping
from pathlib import Path
from xml.dom import minidom
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile


P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
WE = "http://schemas.microsoft.com/office/webextensions/webextension/2010/11"
PCA = "http://schemas.microsoft.com/office/powerpoint/2013/contentapp"
WEB_REL = "http://schemas.microsoft.com/office/2011/relationships/webextension"
WEB_TYPE = "application/vnd.ms-office.webextension+xml"
CATALOG_ID = "fa000000210"
MAC_SUFFIX = "_Mac"
SHIM_FILE = Path(__file__).resolve().parents[1] / "assets" / "harness-native.txt"
SHIM_MARK = "ppt-html portable shim"


def safe_output():
    """Keep a Korean file name from crashing a finished build: piped output (an
    agent, a CI log) is written as UTF-8, and nothing raises on a character the
    console cannot show."""
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream.isatty():
                stream.reconfigure(errors="backslashreplace")
            else:
                stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, OSError, ValueError):
            pass


_COMMENT = re.compile(r"<!--[\s\S]*?(?:-->|$)")


def insert_early(html, snippet):
    """Insert markup before the page's first script: after <meta charset> when
    that comes first (the encoding declaration stays near the top), else after
    <head>, <html> or the doctype (a snippet before the doctype would switch the
    page to quirks mode). Markup inside HTML comments does not count."""
    masked = _COMMENT.sub(lambda m: " " * len(m[0]), html)
    first = re.search(r"<script\b", masked, re.I)
    limit = first.start() if first else len(html)
    for pattern in (r"<meta\b[^>]*\bcharset\b[^>]*>", r"<head\b[^>]*>", r"<html\b[^>]*>", r"<!doctype\b[^>]*>"):
        found = re.search(pattern, masked[:limit], re.I)
        if found:
            return html[:found.end()] + snippet + html[found.end():]
    return html[:limit] + snippet + html[limit:]


FIT_MARK = "ppt-html fit stage"
# The root element becomes a W x H box scaled to the block. No iframe: PowerPoint's content loader
# replaces a block that adds one with "Simulated crash due to iframe addition." (mac-lab run 7).
FIT_STYLE = ("<style>/* ppt-html fit stage */html{width:%(w)dpx!important;height:%(h)dpx!important;"
             "min-width:0!important;max-width:none!important;min-height:0!important;max-height:none!important;"
             "margin:0!important;overflow:hidden!important;transform-origin:0 0!important}"
             # PowerPoint's document is in quirks mode, where a table does not take these from around it (the browser's
             # quirks sheet sets them back). Given back here, under whatever the page says about its tables.
             ":where(table){line-height:inherit;font-size:inherit;font-weight:inherit;font-style:inherit;"
             "font-variant:inherit;white-space:inherit;text-align:inherit;color:inherit}"
             # A page that scrolls the document scrolls its body inside the canvas (data-pphtml-scroll, set by the
             # script below): x / y when the reader may scroll that way, rel for boxes placed on the canvas.
             "html[data-pphtml-scroll] body{height:calc(%(h)dpx - var(--pphtml-mv,0px))!important;min-height:0!important;max-height:none!important;"
             "box-sizing:border-box!important;overflow:hidden!important;scrollbar-width:none;"
             "overscroll-behavior:none!important;scroll-behavior:inherit!important;scroll-snap-type:inherit!important;"
             "scroll-padding:inherit!important}html[data-pphtml-scroll~=x] body{overflow-x:auto!important}"
             "html[data-pphtml-scroll~=y] body{overflow-y:auto!important}"
             "html[data-pphtml-scroll~=rel] body{position:relative!important}"
             "html[data-pphtml-scroll] body::-webkit-scrollbar{display:none}"
             # Modal dialogs shown in the canvas: the browser's own look for :modal and ::backdrop, under the page's.
             ":where(dialog[data-pphtml-modal]){position:fixed;inset-block:0;max-width:calc(100%% - 6px - 2em);"
             "max-height:calc(100%% - 6px - 2em);overflow:auto}dialog[data-pphtml-modal]{z-index:2147483647!important}"
             ":where([data-pphtml-backdrop]){background:rgba(0,0,0,.1)}[data-pphtml-backdrop]{position:fixed!important;"
             "inset:0!important;display:block!important;margin:0!important;padding:0!important;border:0!important;"
             "z-index:2147483646!important}</style>")
# The page script, joined line by line (every line ends a statement or opens / closes a block); "//" lines are notes.
FIT_SCRIPT = r"""
(function(){var W=%(w)d,H=%(h)d,d=document.documentElement,last="",S=1,X=0,i,A=%(a)s,bo;
// PowerPoint for Mac writes the page into its own document, whose html already has a class ("html-style"):
// the page's own attributes of <html> and <body> are dropped where one of that name is there (HTML parser
// rule), so a free page (<html class="ph-free">) got the kit's frame rules back and the kit's white
// background over its own black one (lab run 18). They are put back: class names and style declarations
// added, the other attributes set to the page's values.
function own(e,l){var k,j,n,v,c;if(!e||!l||e.__pphtmlOwn){return;}e.__pphtmlOwn=1;for(k=0;k<l.length;k++){n=l[k][0];v=l[k][1];
try{if(n==="class"){c=v.split(/\s+/);for(j=0;j<c.length;j++){if(c[j]){e.classList.add(c[j]);}}}
else if(n==="style"){if(e.getAttribute("style")!==v){e.style.cssText+=";"+v;}}
else if(e.getAttribute(n)!==v){e.setAttribute(n,v);}}catch(x){}}}
own(d,A.html);own(document.body,A.body);
if(!document.body&&window.MutationObserver){bo=new MutationObserver(function(){if(document.body){own(document.body,A.body);bo.disconnect();}});bo.observe(d,{childList:true});}
document.addEventListener("DOMContentLoaded",function(){own(document.body,A.body);});
// <body onload>: window.onload is the page's own handler then, whoever put the attribute there (the shim in
// assets/harness-native.txt calls it once for a page that got no load event).
for(i=0;A.body&&i<A.body.length;i++){if(A.body[i][0]==="onload"){window.__pphtmlOnload=1;}}
// The real viewport from the getters saved before the page is shown its canvas (as in the Windows host).
// In PowerPoint for Mac 16.115 the root's clientWidth/Height gave a wrong scale (run 8).
function real(n){var o=Object.getOwnPropertyDescriptor(window,n)||Object.getOwnPropertyDescriptor(Window.prototype,n);
return o&&o.get?function(){return o.get.call(window);}:function(){return 0;};}
var rw=real("innerWidth"),rh=real("innerHeight");
try{Object.defineProperty(window,"innerWidth",{configurable:true,get:function(){return W;}});
Object.defineProperty(window,"innerHeight",{configurable:true,get:function(){return H;}});}catch(e){}
// The page lives in its canvas: pointer positions, element boxes, hit tests and the viewport size read in
// canvas px, as in the Windows host (its zoom keeps CSS px). The kit's corner tool bar and pen need this.
// The getter is looked up the prototype chain (WebKit keeps pageX / pageY on UIEvent) and set on o.
function get(o,n,f){var s=o,p;while(s&&!(p=Object.getOwnPropertyDescriptor(s,n))){s=Object.getPrototypeOf(s);}if(p&&p.get&&p.configurable){
Object.defineProperty(o,n,{configurable:true,enumerable:p.enumerable,get:function(){return f(p.get.call(this),this);}});}}
function call(o,n,f){var m=o&&o[n];if(typeof m==="function"){o[n]=function(){return f(m,this,arguments);};}}
function cx(v,t){return t.isTrusted===false?v:(v-X)/S;}
function cy(v,t){return t.isTrusted===false?v:v/S;}
// pageX / pageY add the body's scroll when the body scrolls in the canvas (below).
function px(v,t){return t.isTrusted===false?v:cx(v,t)+sl("scrollLeft");}
function py(v,t){return t.isTrusted===false?v:cy(v,t)+sl("scrollTop");}
var M=window.MouseEvent&&MouseEvent.prototype,T=window.Touch&&Touch.prototype;
for(i=0;i<2;i++){get(M,["clientX","x"][i],cx);get(M,["clientY","y"][i],cy);}
get(M,"pageX",px);get(M,"pageY",py);get(M,"movementX",cy);get(M,"movementY",cy);
get(T,"clientX",cx);get(T,"clientY",cy);get(T,"pageX",px);get(T,"pageY",py);
function box(r){if(S===1&&X===0){return r;}var x=(r.left-X)/S,y=r.top/S,w=r.width/S,h=r.height/S;
return window.DOMRect?new DOMRect(x,y,w,h):{x:x,y:y,left:x,top:y,width:w,height:h,right:x+w,bottom:y+h};}
function rect(m,t,a){return box(m.apply(t,a));}
function rects(m,t,a){var l=m.apply(t,a),o=[],k;if(S===1&&X===0){return l;}
for(k=0;k<l.length;k++){o.push(box(l[k]));}o.item=function(k){return o[k]||null;};return o;}
function at(m,t,a){var q=[].slice.call(a);q[0]=q[0]*S+X;q[1]=q[1]*S;return lift(m.apply(t,q));}
// A modal dialog's backdrop (below) answers as its dialog, as ::backdrop does.
function lift(r){var o,k,e;if(r&&r.__pphtmlDialog){return r.__pphtmlDialog;}if(!Array.isArray(r)){return r;}
o=[];for(k=0;k<r.length;k++){e=r[k]&&r[k].__pphtmlDialog||r[k];if(o.indexOf(e)<0){o.push(e);}}return o;}
var P=[Element.prototype,window.Range&&Range.prototype];
for(i=0;i<2;i++){call(P[i],"getBoundingClientRect",rect);call(P[i],"getClientRects",rects);}
P=["elementFromPoint","elementsFromPoint","caretRangeFromPoint","caretPositionFromPoint"];
for(i=0;i<4;i++){call(Document.prototype,P[i],at);}
call(window.SVGGraphicsElement&&SVGGraphicsElement.prototype,"getScreenCTM",function(m,t,a){var r=m.apply(t,a);
if(r&&!(S===1&&X===0)){try{r.a/=S;r.b/=S;r.c/=S;r.d/=S;r.e=(r.e-X)/S;r.f/=S;}catch(e){}}return r;});
// The element that reports the viewport size: the root, or body in quirks mode (PowerPoint for Mac runs pages so).
function view(t){return document.compatMode==="BackCompat"?t===document.body:t===d;}
get(Element.prototype,"clientWidth",function(v,t){return view(t)&&Math.abs(v-rw())<2?W:v;});
get(Element.prototype,"clientHeight",function(v,t){return view(t)&&Math.abs(v-rh())<2?H:v;});
// Size tests in script answer for the canvas too (the style sheets were rewritten by the builder).
var mm=window.matchMedia;
if(mm){window.matchMedia=function(q){return mm.call(window,String(q).replace(/\(\s*(?:(min|max)-)?(width|height|aspect-ratio|orientation)\s*:\s*([^()]*?)\s*\)/gi,function(f,p,n,v){
var a=n.toLowerCase(),c=a==="width"?W:a==="height"?H:W/H,u;v=v.toLowerCase();p=(p||"").toLowerCase();
if(a==="orientation"){if(p||(v!=="portrait"&&v!=="landscape")){return f;}u=v===(H>=W?"portrait":"landscape");}
else{if(a==="aspect-ratio"){u=v.split("/");u=parseFloat(u[0])/(u.length>1?parseFloat(u[1]):1);}
else{u=/^(-?[\d.]+)\s*(px|r?em)?$/.exec(v);if(!u){return f;}u=parseFloat(u[1])*(u[2]&&u[2]!=="px"?16:1);}
if(!isFinite(u)){return f;}u=p==="min"?c>=u-1e-9:p==="max"?c<=u+1e-9:Math.abs(c-u)<1e-9;}
return u?"(min-width:0px)":"(min-width:100000px)";}));};}
// A page that scrolls the document (a scroll-driven slide: window.scrollTo over a tall spacer under a fixed stage).
// The root's transform holds position:fixed boxes, so a scrolled viewport would carry the stage away. Once the page
// scrolls (scrollTo / scrollBy / scrollTop, scrollIntoView past the canvas, a wheel the page leaves alone), the body
// scrolls instead, inside the canvas, and window.scrollY, the root's scrollTop / scrollHeight and the document's
// scroll events go to and come from it. Pages that never scroll are left as they are.
var sheet=document.currentScript&&document.currentScript.previousElementSibling,want="",cls="",mo,seen=0,wt=0,fixedAt=0,lh=location.hash,gx=0,gy=null,gt=0;
var rsx=real("scrollX"),rsy=real("scrollY"),wto=window.scrollTo,EP=Element.prototype,nat={};
for(i=0;i<2;i++){nat[["scrollHeight","scrollWidth"][i]]=(Object.getOwnPropertyDescriptor(EP,["scrollHeight","scrollWidth"][i])||{}).get;}
function on(){return d.hasAttribute("data-pphtml-scroll");}
function quirks(){return document.compatMode==="BackCompat";}
function sl(n){var b=document.body;return b&&on()?b[n]:0;}
// The stage's own style element (found again by its mark if PowerPoint moved it).
function mine(){var l,k;if(sheet&&sheet.tagName==="STYLE"&&sheet.textContent.indexOf("/* ppt-html fit stage */")===0){return sheet;}
l=document.getElementsByTagName("style");for(k=0;k<l.length;k++){if(l[k].textContent.indexOf("/* ppt-html fit stage */")===0){return (sheet=l[k]);}}return null;}
// Which ways the reader could scroll the document in the Windows host: the page's overflow there (the root's, else
// the body's) is auto, scroll or not set, and the content goes past the canvas that way. Read with the stage's
// rules and the root's scale off for that moment (the root's own scroll size: canvas px in quirks mode; the
// viewport's, at least 742 px high, otherwise).
function wish(){var b=document.body,o,p,f,q,h,c,x,y;if(!b||!mine()||!nat.scrollHeight||!nat.scrollWidth){return "";}
o=d.style.getPropertyValue("overflow");p=d.style.getPropertyPriority("overflow");f=d.style.getPropertyValue("transform");
q=d.style.getPropertyPriority("transform");sheet.disabled=true;if(p){d.style.removeProperty("overflow");}d.style.removeProperty("transform");
h=getComputedStyle(d);x=h.overflowX;y=h.overflowY;if(x==="visible"&&y==="visible"){c=getComputedStyle(b);x=c.overflowX;y=c.overflowY;}
x=/auto|scroll|visible/.test(x)&&nat.scrollWidth.call(d)>W+1;y=/auto|scroll|visible/.test(y)&&nat.scrollHeight.call(d)>(quirks()?H:Math.max(H,rh()))+1;
if(q==="important"&&last){d.style.setProperty("transform",last,"important");}else if(f){d.style.setProperty("transform",f,q);}
sheet.disabled=false;if(p){d.style.setProperty("overflow",o,p);}return (x?" x":"")+(y?" y":"");}
function relay(e){if(e.target===document.body){try{document.dispatchEvent(new Event(e.type,{bubbles:true}));}catch(x){}}}
// The viewport back to its corner without a smooth scroll (html{scroll-behavior:smooth} would animate it).
function home(){var v=d.style.getPropertyValue("scroll-behavior"),p=d.style.getPropertyPriority("scroll-behavior");
d.style.setProperty("scroll-behavior","auto","important");wto.call(window,0,0);if(v){d.style.setProperty("scroll-behavior",v,p);}else{d.style.removeProperty("scroll-behavior");}}
// The body gets the canvas height less its margins (border-box), and boxes placed on the canvas scroll with it as
// with the document (position:relative) when the body sits in the canvas's corner.
function enter(){var b=document.body,cs,r,x=0,y=0;if(!b){return false;}
if(!on()){x=rsx();y=rsy();cs=getComputedStyle(b);want=wish();
d.style.setProperty("--pphtml-mv",((parseFloat(cs.marginTop)||0)+(parseFloat(cs.marginBottom)||0))+"px");
r=cs.position==="static"&&!(parseFloat(cs.marginTop)||parseFloat(cs.marginLeft));b.addEventListener("scroll",relay);b.addEventListener("scrollend",relay);}
else{r=(" "+d.getAttribute("data-pphtml-scroll")+" ").indexOf(" rel ")>=0;}
d.setAttribute("data-pphtml-scroll","on"+want+(r?" rel":""));if(x||y){home();b.scrollLeft=x/S;b.scrollTop=y/S;}return true;}
function check(){var w;if(on()){w=wish();if(w!==want){want=w;enter();}}}
// PowerPoint inserts the page with readyState already "complete" and no DOMContentLoaded or load: the timer looks too.
function watch(){var b=document.body,c;if(mo&&b&&!seen){seen=1;mo.observe(b,{attributes:true,attributeFilter:["class"]});}
c=d.className+"|"+(b?"b "+b.className:"");if(c!==cls){cls=c;check();}}
// A wheel over a position:fixed box (the stage of a scroll-driven slide) does not reach the body: the body is not
// in that box's containing block chain. Unless the page takes the wheel or a box inside scrolls with it, the body
// scrolls by it, as far as the document does in the Windows host for the same wheel. It answers after the page's
// own wheel handlers on window, also those added later.
function inner(el,dx,dy){var b=document.body,cs;for(;el&&el!==b&&el!==d&&el.nodeType===1;el=el.parentNode){cs=getComputedStyle(el);
if(dy&&/auto|scroll/.test(cs.overflowY)&&(dy>0?el.scrollTop+el.clientHeight<el.scrollHeight-1:el.scrollTop>0)){return true;}
if(dx&&/auto|scroll/.test(cs.overflowX)&&(dx>0?el.scrollLeft+el.clientWidth<el.scrollWidth-1:el.scrollLeft>0)){return true;}}return false;}
function wheel(e){var b=document.body,t,k=e.deltaMode===1?16:e.deltaMode===2?H:1,dx,dy;if(!b||e.defaultPrevented||e.ctrlKey){return;}
if(!on()){if(Date.now()-wt<1000){return;}wt=Date.now();if(!wish()){return;}enter();}
t=" "+(d.getAttribute("data-pphtml-scroll")||"")+" ";dx=t.indexOf(" x ")>=0?e.deltaX*k:0;dy=t.indexOf(" y ")>=0?e.deltaY*k:0;
if(!(dx||dy)||inner(e.target,dx,dy)){return;}e.preventDefault();
// A mouse wheel notch glides, as the Windows host scrolls it (a page that snaps to sections reads the glide), and
// notches in a row add up to one glide; a trackpad's small steps follow the finger.
var now=Date.now();if(Math.max(Math.abs(dx),Math.abs(dy))<50){gy=null;b.scrollBy(dx,dy);return;}
if(gy===null||now-gt>450){gx=b.scrollLeft;gy=b.scrollTop;}gt=now;gx=Math.max(0,Math.min(b.scrollWidth-port("Width"),gx+dx));
gy=Math.max(0,Math.min(b.scrollHeight-port("Height"),gy+dy));b.scrollTo({left:gx,top:gy,behavior:"smooth"});}
// The body's own scroll box. In quirks mode its clientWidth / clientHeight are the viewport's (the canvas, above),
// larger than the box by the body's margins: the glide stopped that far short of the end.
function port(n){var b=document.body;return quirks()?b["offset"+n]:b["client"+n];}
var wadd=window.addEventListener,wrm=window.removeEventListener;wadd.call(window,"wheel",wheel,{passive:false});
window.addEventListener=function(type,fn){var r=wadd.apply(window,arguments);if(type==="wheel"&&fn!==wheel){
wrm.call(window,"wheel",wheel,{passive:false});wadd.call(window,"wheel",wheel,{passive:false});}return r;};
function moved(a){var o=a[0];if(a.length===1&&o&&typeof o==="object"){return !!(+o.top||+o.left);}return !!(+a[0]||+a[1]);}
function pass(o,n,is){var m=o&&o[n];if(typeof m!=="function"){return;}
o[n]=function(){var b=document.body,t=this===undefined||this===null?window:this;
if(b&&is(t)&&(on()||moved(arguments)&&enter())){return b[n].apply(b,arguments);}return m.apply(t,arguments);};}
P=["scrollTo","scroll","scrollBy"];
for(i=0;i<3;i++){pass(window,P[i],function(){return true;});
pass(EP,P[i],function(t){return t===d||t===document.body&&quirks()&&!on();});}
// scrollIntoView of an element past the canvas that only the document's scroll can bring in (not in a fixed box or
// in a box that clips or scrolls): the body scrolls, smoothly if asked.
function fixedIn(el){for(;el&&el.nodeType===1&&el!==document.body;el=el.parentNode){if(getComputedStyle(el).position==="fixed"){return true;}}return false;}
function needs(el){var r=el.getBoundingClientRect(),p,cs;if(r.top>=-1&&r.bottom<=H+1&&r.left>=-1&&r.right<=W+1){return false;}
if(getComputedStyle(el).position==="fixed"){return false;}for(p=el.parentNode;p&&p.nodeType===1&&p!==document.body;p=p.parentNode){cs=getComputedStyle(p);
if(cs.position==="fixed"||cs.overflowX!=="visible"||cs.overflowY!=="visible"){return false;}}return true;}
// One in a fixed box: the Windows host's document does not scroll for it (inner boxes still do).
call(EP,"scrollIntoView",function(m,t,a){if(fixedIn(t)){fixedAt=Date.now();}else if(!on()&&document.body&&needs(t)){enter();}return m.apply(t,a);});
// A link to #id past the canvas: the body takes the scroll before the browser does it.
document.addEventListener("click",function(e){var a=e.target&&e.target.closest&&e.target.closest("a[href^='#']"),g;if(!a||on()){return;}
try{g=document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));}catch(x){}if(g&&needs(g)){enter();}},true);
function sv(n,a){var g=real(n);try{Object.defineProperty(window,n,{configurable:true,get:function(){var b=document.body;return b&&on()?b[a]:g()/S;}});}catch(e){}}
sv("scrollX","scrollLeft");sv("pageXOffset","scrollLeft");sv("scrollY","scrollTop");sv("pageYOffset","scrollTop");
function sp(n){var p=Object.getOwnPropertyDescriptor(EP,n);if(!p||!p.get||!p.set||!p.configurable){return;}
Object.defineProperty(EP,n,{configurable:true,enumerable:p.enumerable,
get:function(){var b=document.body;return b&&this===d&&on()?p.get.call(b):p.get.call(this);},
set:function(v){var b=document.body;if(b&&(this===d||this===b&&quirks()&&!on())&&(on()||+v&&enter())){p.set.call(b,v);}else{p.set.call(this,v);}}});}
sp("scrollTop");sp("scrollLeft");
// The document's scroll size in canvas px, as the Windows host reports it before and after the body scrolls. In
// quirks mode the root's own size is in canvas px already; the viewport's (standards mode, or body in quirks mode)
// is in block px and at least the block's height, so a short page is measured by its body.
function size(n,c,v,t){var b=document.body,r,q=quirks();if(!b){return v;}if(t===d&&q){return Math.max(c,on()?b[n]:v);}
if(!(t===d||t===b&&q&&!on())){return v;}if(on()){return Math.max(c,b[n]);}if(n==="scrollHeight"&&v>rh()+1){return Math.round(v/S);}
r=b.getBoundingClientRect();return Math.max(c,Math.ceil((n==="scrollHeight"?r.bottom:r.right)-1e-6));}
get(EP,"scrollHeight",function(v,t){return size("scrollHeight",H,v,t);});
get(EP,"scrollWidth",function(v,t){return size("scrollWidth",W,v,t);});
get(Document.prototype,"scrollingElement",function(v){return v||(on()&&quirks()?document.body:v);});
// The viewport scrolled all the same (focus, location.hash): back to its corner. The offset goes to the body (for a
// new #fragment, the body scrolls to it), unless it came from a fixed box, which the Windows host's document
// would not scroll for.
addEventListener("scroll",function(e){var b=document.body,x=rsx(),y=rsy(),g=null;if(e.target!==document||!b||!(x||y)){return;}
if(fixedIn(document.activeElement)||Date.now()-fixedAt<1000){home();return;}if(location.hash!==lh){lh=location.hash;
try{g=lh.length>1&&document.getElementById(decodeURIComponent(lh.slice(1)));}catch(z){}}
if(on()){home();b.scrollLeft+=x/S;b.scrollTop+=y/S;}else{enter();}
if(g){g.scrollIntoView({behavior:getComputedStyle(d).scrollBehavior==="smooth"?"smooth":"auto"});}},true);
if(window.MutationObserver){mo=new MutationObserver(watch);mo.observe(d,{attributes:true,attributeFilter:["class"]});}
document.addEventListener("DOMContentLoaded",watch);addEventListener("load",watch);setTimeout(watch,0);
// The top layer is drawn outside the root's transform: a modal dialog would come up at the block's own size.
// It is shown in the canvas instead (show() and data-pphtml-modal) with an element after it for ::backdrop, and
// the page's :modal and ::backdrop rules are copied for them next to the originals (in imported sheets too). A
// click on the backdrop goes to the dialog and Esc cancels it, as for a modal dialog.
var DP=window.HTMLDialogElement&&HTMLDialogElement.prototype,mods=[],sm;
function cut(s){var o=[],p=[],k,c,z=0,a=0;for(k=0;k<s.length;k++){c=s.charAt(k);if(c==="("||c==="["){z++;}
else if(c===")"||c==="]"){z--;}else if(c===","&&!z){p.push(s.slice(a,k));a=k+1;}}p.push(s.slice(a));
for(k=0;k<p.length;k++){c=p[k].trim();if(/::?backdrop\b|:modal\b/i.test(c)){o.push(c.replace(/(^|[\s>+~(,])(::?backdrop\b)/gi,"$1*$2")
.replace(/:modal\b/gi,"[data-pphtml-modal]").replace(/::?backdrop\b/gi,"+[data-pphtml-backdrop]"));}}return o.join(",");}
function rules(l){var k,r,q;for(k=0;k<l.length;k++){r=l[k];if(r.styleSheet){try{rules(r.styleSheet.cssRules);}catch(e){}continue;}
if(r.cssRules&&!r.selectorText){try{rules(r.cssRules);}catch(e){}continue;}
if(r.__pphtml||!r.selectorText||!/backdrop|:modal/i.test(r.selectorText)){continue;}r.__pphtml=1;q=cut(r.selectorText);
if(q){try{(r.parentRule||r.parentStyleSheet).insertRule(q+"{"+r.style.cssText+"}",k+1);k++;}catch(e){}}}}
function mirror(){var l=document.styleSheets,k;for(k=0;k<l.length;k++){try{if(l[k].ownerNode!==mine()){rules(l[k].cssRules);}}catch(e){}}}
function back(dl){var b=dl.__pphtmlBack,k;dl.__pphtmlBack=null;dl.removeAttribute("data-pphtml-modal");
if(b&&b.parentNode){b.parentNode.removeChild(b);}for(k=mods.length-1;k>=0;k--){if(mods[k]===dl){mods.splice(k,1);}}}
function sweep(){for(var k=mods.length-1;k>=0;k--){if(!mods[k].open||!mods[k].isConnected){back(mods[k]);}}}
function fwd(e){var dl=this.__pphtmlDialog,C,o;if(!dl||!e.isTrusted){return;}e.stopPropagation();
if(!dl.open||!dl.isConnected){back(dl);return;}C=window.PointerEvent&&e instanceof PointerEvent?PointerEvent:MouseEvent;
o={bubbles:true,cancelable:e.cancelable,composed:true,view:window,detail:e.detail,screenX:e.screenX,screenY:e.screenY,
clientX:e.clientX,clientY:e.clientY,ctrlKey:e.ctrlKey,shiftKey:e.shiftKey,altKey:e.altKey,metaKey:e.metaKey,button:e.button,
buttons:e.buttons,pointerId:e.pointerId,pointerType:e.pointerType,isPrimary:e.isPrimary,width:e.width,height:e.height,pressure:e.pressure};
if(!dl.dispatchEvent(new C(e.type,o))){e.preventDefault();}}
var mw=window.MutationObserver&&new MutationObserver(function(l){for(var k=0;k<l.length;k++){if(!l[k].target.open){back(l[k].target);}}});
if(DP&&DP.showModal&&DP.show){sm=DP.showModal;
DP.showModal=function(){var b,k,E=["pointerdown","pointerup","mousedown","mouseup","click","dblclick","auxclick","contextmenu"];
if(!this.isConnected||this.open&&!this.hasAttribute("data-pphtml-modal")){return sm.call(this);}if(this.open){return;}
if(this.__pphtmlBack){back(this);}mirror();this.setAttribute("data-pphtml-modal","");b=document.createElement("pphtml-backdrop");
b.setAttribute("data-pphtml-backdrop","");b.__pphtmlDialog=this;for(k=0;k<E.length;k++){b.addEventListener(E[k],fwd);}
this.parentNode.insertBefore(b,this.nextSibling);this.__pphtmlBack=b;mods.push(this);
if(mw){mw.observe(this,{attributes:true,attributeFilter:["open"]});}this.show();};}
addEventListener("keydown",function(e){var dl=null,k;if(e.key!=="Escape"&&e.keyCode!==27){return;}
for(k=mods.length-1;k>=0&&!dl;k--){if(mods[k].open&&mods[k].isConnected){dl=mods[k];}}if(!dl){return;}
setTimeout(function(){var c;if(e.defaultPrevented||!dl.open){return;}try{c=new Event("cancel",{cancelable:true});}catch(x){return;}
if(dl.dispatchEvent(c)){dl.close();}},0);},true);
// PowerPoint for Mac reports a viewport taller than the visible area (967 x 742 for 1024 x 576 on
// screen): the width decides, the height only when it is shorter than the canvas aspect.
// PowerPoint adds a style element (.html-style, .no-body-styles, .parent-iframe-*-style,
// :root{color-scheme:light dark}) that sizes html and body to fit-content and makes body
// display:block, which breaks a body grid (read in run 10). The page is drawn as written.
function plain(){var l=document.getElementsByTagName("style");for(var k=0;k<l.length;k++){
if(!l[k].__pphtml&&l[k].textContent.indexOf(".parent-iframe-html-style")>=0){l[k].__pphtml=1;l[k].disabled=true;}}}
function fit(){plain();var vw=rw(),vh=rh();if(!vw){return;}var s=vw/W;if(vh&&vh<H*s){s=vh/H;}
var x=(vw-W*s)/2,t="translate("+x+"px,0px) scale("+s+")";S=s;X=x;window.__pphtmlFit=[vw,vh,s];
// Inline !important: a page rule such as html.html-style{width:100%!important} outranks the
// style element above by specificity (the Mac example had one; run 9 scaled it twice).
// Set again when the page has rewritten the root's inline style (style.cssText="...").
if(t!==last||d.style.getPropertyPriority("transform")!=="important"){last=t;var p={width:W+"px",height:H+"px","min-width":"0","max-width":"none",
"min-height":"0","max-height":"none",margin:"0",overflow:"hidden","transform-origin":"0 0",transform:t};
for(var k in p){d.style.setProperty(k,p[k],"important");}}}
fit();addEventListener("resize",fit);if(window.visualViewport){visualViewport.addEventListener("resize",fit);}
document.addEventListener("DOMContentLoaded",fit);addEventListener("load",fit);setInterval(function(){fit();sweep();watch();},500);
})();
"""
FIT_HEAD = (FIT_STYLE + "<script>/* ppt-html fit stage */"
            + "".join(line.strip() for line in FIT_SCRIPT.splitlines() if line.strip() and not line.strip().startswith("//"))
            + "</script>")


# A width / height / aspect-ratio / orientation test of a media query: "(max-width: 960px)", "(orientation: portrait)",
# "(width >= 600px)", "(400px < width <= 900px)", "(width)". device-width and the like are left alone.
_MEDIA_FEATURE = re.compile(
    r'\(\s*(?:(min|max)-)?(width|height|aspect-ratio|orientation)\s*(?::\s*([^()]*?)\s*)?\)'
    r'|\(\s*(?:([^()<>=:]+?)\s*(<=?|>=?|=)\s*)?(width|height|aspect-ratio)\s*(?:(<=?|>=?|=)\s*([^()<>=:]+?)\s*)?\)',
    re.I)
_MEDIA_UNIT = {'px': 1, 'em': 16, 'rem': 16, 'pt': 4 / 3, 'pc': 16, 'in': 96, 'cm': 96 / 2.54, 'mm': 96 / 25.4, 'q': 96 / 101.6}
MEDIA_TRUE, MEDIA_FALSE = '(min-width:0px)', '(min-width:100000px)'
# url(...) as one CSS token. A quoted address may hold ")" (an inline SVG with filter='url(#n)'): read to the
# first ")" it ended early, and the quote left over hid the rules up to the next quote from the two passes below.
_CSS_URL = r'url\(\s*(?:"[^"\\]*(?:\\[\s\S][^"\\]*)*"|' r"'[^'\\]*(?:\\[\s\S][^'\\]*)*')" r'\s*\)|url\([^)]*\)'
# @media preludes in CSS text, past comments, strings and url(...).
_MEDIA_RULE = re.compile(r'/\*[\s\S]*?\*/|' + _CSS_URL + r'|"(?:\\.|[^"\\])*"|' r"'(?:\\.|[^'\\])*'" r'|(@media\b)([^{;]*)', re.I)
_MEDIA_ATTR = re.compile(r'(<(?:style|link|source)\b[^>]*?\smedia\s*=\s*)(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'>]+))', re.I)


def _media_value(text, feature):
    text = text.strip().lower()
    if feature == 'aspect-ratio':
        m = re.fullmatch(r'(\d*\.?\d+)\s*(?:/\s*(\d*\.?\d+))?', text)
        if not m or (m[2] is not None and float(m[2]) == 0):
            return None
        return float(m[1]) / (float(m[2]) if m[2] is not None else 1)
    m = re.fullmatch(r'(-?\d*\.?\d+)\s*([a-z]*)', text)
    if not m or (m[2] not in _MEDIA_UNIT and not (m[2] == '' and float(m[1]) == 0)):
        return None
    return float(m[1]) * _MEDIA_UNIT.get(m[2], 1)


def _media_compare(a, op, b):
    return {'<': a < b - 1e-9, '<=': a <= b + 1e-9, '>': a > b + 1e-9, '>=': a >= b - 1e-9, '=': abs(a - b) <= 1e-9}[op]


def canvas_media(query, width, height):
    """The viewport-size tests of a media query answered for a width x height canvas.

    Each test becomes one that is always or never true, so the rest of the query
    (screen, print, hover, prefers-*, not / or) still works as written."""
    sizes = {'width': width, 'height': height, 'aspect-ratio': width / height}

    def answer(m):
        if m[2]:
            feature, value = m[2].lower(), m[3]
            if feature == 'orientation':
                value = (value or '').strip().lower()
                if m[1] or value not in ('portrait', 'landscape'):
                    return m[0]
                return MEDIA_TRUE if value == ('portrait' if height >= width else 'landscape') else MEDIA_FALSE
            if value is None:
                return m[0] if m[1] else (MEDIA_TRUE if sizes[feature] else MEDIA_FALSE)
            number = _media_value(value, feature)
            if number is None:
                return m[0]
            op = {'min': '>=', 'max': '<='}.get((m[1] or '').lower(), '=')
            return MEDIA_TRUE if _media_compare(sizes[feature], op, number) else MEDIA_FALSE
        feature = m[6].lower()
        if m[5] is None and m[7] is None:
            return m[0]
        ok = True
        for value, op, left in ((m[4], m[5], True), (m[8], m[7], False)):
            if op is None:
                continue
            number = _media_value(value, feature)
            if number is None:
                return m[0]
            ok = ok and (_media_compare(number, op, sizes[feature]) if left else _media_compare(sizes[feature], op, number))
        return MEDIA_TRUE if ok else MEDIA_FALSE
    return _MEDIA_FEATURE.sub(answer, query)


def canvas_media_rules(css, width, height):
    """canvas_media for every @media rule of a style sheet."""
    return _MEDIA_RULE.sub(lambda m: m[0] if m[1] is None else m[1] + canvas_media(m[2], width, height), css)


# CSS tokens: comments, url(...), strings, or a length in viewport units (lvh, svw, dvh and the like included).
_VIEWPORT_LENGTH = re.compile(r'/\*[\s\S]*?\*/|' + _CSS_URL + r'|"(?:\\.|[^"\\])*"|' r"'(?:\\.|[^'\\])*'"
                              r'|(?<![\w.#-])(-?(?:\d+\.\d*|\.\d+|\d+))[sld]?(vw|vh|vmin|vmax|vi|vb)\b', re.I)
# HTML tokens: a comment, a raw-text element (its start tag, its text, its end tag) or a start tag. Text between
# them (a <pre> that shows markup, say) is not CSS; neither is the text of a script.
_HTML_TOKEN = re.compile(r'<!--[\s\S]*?(?:-->|$)'
                         r'|(<(script|style|textarea|title|xmp|noscript)\b(?:"[^"]*"|\'[^\']*\'|[^\'">])*>)([\s\S]*?)(</\2\s*>|$)'
                         r'|<[a-zA-Z][\w:-]*(?:"[^"]*"|\'[^\']*\'|[^\'">])*>', re.I)
_STYLE_ATTR = re.compile(r'(\sstyle\s*=\s*)(?:"([^"]*)"|\'([^\']*)\')', re.I)
# A style sheet the builder pulled in through @import, as a data URL (page_prep.css_text).
_CSS_IMPORT_DATA = re.compile(r'(@import\s+(?:url\(\s*)?["\']?data:text/css(?:;charset=[\w-]+)?;base64,)([A-Za-z0-9+/=]+)', re.I)


def canvas_units(css, width, height):
    """Viewport lengths in CSS text as px of a width x height canvas (url(), strings and comments untouched)."""
    per = {"vw": width, "vi": width, "vh": height, "vb": height, "vmin": min(width, height), "vmax": max(width, height)}

    def to_px(match):
        if match.group(1) is None:
            return match.group(0)
        return f"{float(match.group(1)) * per[match.group(2).lower()] / 100:g}px"
    return _VIEWPORT_LENGTH.sub(to_px, css)


def fit_stage(html, width=1280, height=720):
    """Show a page written for a width x height canvas scaled to the content block.

    Measured in PowerPoint for Mac 16.115 (dev/mac-lab): a block on a full 16:9
    slide shown 1024 x 576 on a 1024 x 768 screen gets a 967 x 742 CSS px viewport
    (device pixel ratio 1.06), so the bottom of a page laid out for it was cut off,
    and PowerPoint adds html-style rules to the document. Here the root element is
    held at the canvas size and scaled to the block's width and the canvas aspect,
    the way the Windows host scales its fixed window. The page sees the canvas as
    its viewport, as in the Windows host: vw/vh/vmin/vmax in style sheets and style
    attributes become px of the canvas, width/height media queries in style sheets,
    media attributes and matchMedia are answered for it, innerWidth/innerHeight
    report it, and pointer positions, element boxes and hit tests are in its px.
    """
    # Look for the inserted element itself: a page may mention the mark in its own text (the lab probe did).
    if "<style>/* " + FIT_MARK + " */html{" in html:
        return html

    def sheet(css):
        css = canvas_media_rules(canvas_units(css, width, height), width, height)

        def imported(m):
            text = base64.b64decode(m[2]).decode("utf-8", "replace")
            return m[1] + base64.b64encode(sheet(text).encode("utf-8")).decode("ascii")
        return _CSS_IMPORT_DATA.sub(imported, css)

    def attribute(m):
        quote, value = ('"', m[2]) if m[2] is not None else ("'", m[3])
        return m[1] + quote + canvas_units(value, width, height) + quote

    def media(m):
        value = next(v for v in (m[2], m[3], m[4]) if v is not None)
        return m[1] + '"' + canvas_media(value, width, height) + '"'

    def tag(text):
        return _MEDIA_ATTR.sub(media, _STYLE_ATTR.sub(attribute, text))

    own = {}

    def token(m):
        if m[0].startswith("<!--"):
            return m[0]
        if m[1] is None:
            text = tag(m[0])
            name = _TAG_NAME.match(text)[1].lower()
            if name in ("html", "body") and name not in own:
                own[name] = tag_attributes(text)
            return text
        body = sheet(m[3]) if m[2].lower() == "style" else m[3]
        return tag(m[1]) + body + m[4]
    html = _HTML_TOKEN.sub(token, html)
    # The attributes go into a script: no "</script" or "<!--" in it.
    data = json.dumps(own, ensure_ascii=True).replace("<", "\\u003c")
    return insert_early(html, FIT_HEAD % {"w": width, "h": height, "a": data})


_TAG_NAME = re.compile(r"<([a-zA-Z][\w:-]*)")
_ATTRIBUTE = re.compile(r'([^\s"\'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+)))?')


def tag_attributes(tag):
    """[[name, value], ...] of a start tag, first of each name, values unescaped."""
    inner = tag[_TAG_NAME.match(tag).end():].rstrip(">")
    found = []
    for m in _ATTRIBUTE.finditer(inner):
        name = m[1].lower()
        if all(name != n for n, _ in found):
            found.append([name, html_text.unescape(next((v for v in m.groups()[1:] if v is not None), ""))])
    return found


def add_shim(html, key=None):
    """Give a page the pptHtml API the Windows host provides (see assets/harness-native.txt).

    In a content block navigation is a no-op, pptshow fires once the page has
    loaded and saveState lasts while the page is open. Every content block of
    PowerPoint for Mac shares one localStorage, so key (deck and slide) keeps the
    saved state of one page apart from the others.
    """
    shim = SHIM_FILE.read_text(encoding="utf-8").strip()
    if shim[:shim.index("*/") + 2] in html:
        return html
    if key is not None:
        shim = shim.replace('(document.title||"page")', json.dumps(str(key), ensure_ascii=True))
    return insert_early(html, shim)


def keep_permissions(path):
    """A temporary file is private (0600 on macOS and Linux): give the delivered file the usual permissions."""
    if os.name != "nt":
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(path, 0o666 & ~mask)


def _children(parent, ns, name):
    return [node for node in parent.childNodes
            if node.namespaceURI == ns and node.localName == name]


def _one(parent, ns, name):
    matches = _children(parent, ns, name)
    if len(matches) != 1:
        raise ValueError(f"Expected one {name} in {parent.nodeName}, found {len(matches)}")
    return matches[0]


def _add(parent, ns, tag, **attrs):
    node = parent.ownerDocument.createElementNS(ns, tag)
    for key, value in attrs.items():
        node.setAttribute(key, value)
    parent.appendChild(node)
    return node


def _xml(doc):
    # Keep original namespace declarations, including prefixes used only by
    # mc:Requires or mc:Ignorable. ElementTree would discard such bindings.
    return doc.toxml(encoding="utf-8")


def _rels_path(part):
    folder, name = posixpath.split(part)
    return posixpath.join(folder, "_rels", name + ".rels")


def _target(source, rel):
    if rel.getAttribute("TargetMode") == "External":
        raise ValueError(f"Expected an embedded target in {source}")
    target = rel.getAttribute("Target")
    path = posixpath.normpath(posixpath.join(posixpath.dirname(source), target)).lstrip("/")
    if not target or path.startswith("../") or path == "..":
        raise ValueError(f"Invalid part target {target!r} in {source}")
    return path


def _relationship(relationships, rid, rel_type):
    matches = [rel for rel in _children(relationships, PR, "Relationship")
               if rel.getAttribute("Id") == rid and rel.getAttribute("Type") == rel_type]
    if len(matches) != 1:
        raise ValueError(f"Expected one {rel_type.rsplit('/', 1)[-1]} relationship for {rid!r}")
    return matches[0]


def _new_relationship(root, rel_type, target):
    ids = {rel.getAttribute("Id") for rel in _children(root, PR, "Relationship")}
    index = 1
    while f"rId{index}" in ids:
        index += 1
    tag = f"{root.prefix}:Relationship" if root.prefix else "Relationship"
    return _add(root, PR, tag, Id=f"rId{index}", Type=rel_type, Target=target)


def _web_part(html, image_rid):
    doc = minidom.parseString(f'<we:webextension xmlns:we="{WE}" xmlns:r="{R}"/>')
    root = doc.documentElement
    root.setAttribute("id", "{" + str(uuid.uuid4()).upper() + "}")
    _add(root, WE, "we:reference", id=CATALOG_ID, version="1.0.0.0",
         store="en-US", storeType="sdxcatalog")
    _add(root, WE, "we:alternateReferences")
    props = _add(root, WE, "we:properties")
    _add(props, WE, "we:property", name="contentBlockHtml", value=json.dumps(html, ensure_ascii=True))
    _add(root, WE, "we:bindings")
    _add(root, WE, "we:snapshot").setAttributeNS(R, "r:embed", image_rid)
    return _xml(doc)


def mac_path(deck):
    """The file for PowerPoint for Mac that belongs to a deck: talk.pptm -> talk_Mac.pptm.

    Why there are two files: no single one is right in both programs. The content block is the only thing that
    runs a page in PowerPoint for Mac. PowerPoint for Windows takes the same block for an add-in: without the
    interactive content of Microsoft 365 it says "cannot start because it isn't set up properly" over the page,
    and with it the slide comes up late. What was tried to tell the two apart inside one file (December 2026,
    PowerPoint for Windows 16.0.20625 and for Mac 16.115.3): both know the same namespaces in mc:Choice Requires,
    and both leave a block with frozen="1" a picture. See references/mac-powerpoint.md."""
    deck = Path(deck)
    return deck.with_name(deck.stem + MAC_SUFFIX + deck.suffix)


def _locate_shape(tree, name):
    found = []
    for child in tree.childNodes:
        wrapper = child.namespaceURI == MC and child.localName == "AlternateContent"
        parent = _children(child, MC, "Fallback") if wrapper else []
        shapes = list(parent[0].childNodes) if parent else [child]
        for shape in shapes:
            if shape.namespaceURI != P or shape.localName not in ("pic", "sp"):
                continue
            nv = _one(shape, P, "nvPicPr" if shape.localName == "pic" else "nvSpPr")
            props = _one(nv, P, "cNvPr")
            if props.getAttribute("name") == name:
                found.append((shape, props, child if wrapper else None))
    if len(found) != 1:
        raise ValueError(f"Expected one top-level picture named {name!r}, found {len(found)}")
    return found[0]


def _wrap_shape(tree, shape, props, xfrm, rid):
    doc = tree.ownerDocument
    alternate = doc.createElementNS(MC, "mc:AlternateContent")
    for prefix, uri in (("mc", MC), ("we", WE), ("pca", PCA), ("p", P), ("a", A), ("r", R)):
        alternate.setAttribute("xmlns:" + prefix, uri)
    tree.replaceChild(alternate, shape)
    choice = _add(alternate, MC, "mc:Choice", Requires="we pca")
    frame = _add(choice, P, "p:graphicFrame")
    nv = _add(frame, P, "p:nvGraphicFramePr")
    block_props = nv.appendChild(props.cloneNode(True))
    # The picture of a Windows build runs the host macro on click; the block itself takes the clicks (and a
    # macro action would only meet the macro warning on a Mac). The picture in the fallback keeps it.
    for link in [n for n in block_props.childNodes if n.namespaceURI == A and n.localName in ("hlinkClick", "hlinkHover")]:
        block_props.removeChild(link)
    _add(_add(nv, P, "p:cNvGraphicFramePr"), A, "a:graphicFrameLocks", noGrp="1")
    _add(nv, P, "p:nvPr")
    # graphicFrame uses p:xfrm, while a picture uses a:xfrm. Copy its
    # rotation/flips as well as its offset and extent.
    frame_xfrm = _add(frame, P, "p:xfrm")
    for key, value in xfrm.attributes.items():
        frame_xfrm.setAttribute(key, value)
    for node in xfrm.childNodes:
        frame_xfrm.appendChild(node.cloneNode(True))
    data = _add(_add(frame, A, "a:graphic"), A, "a:graphicData", uri=WE)
    _add(data, WE, "we:webextensionref").setAttributeNS(R, "r:id", rid)
    _add(alternate, MC, "mc:Fallback").appendChild(shape)


def _picture_image(shape):
    props = _one(shape, P, "spPr")
    fill = (_one(shape, P, "blipFill") if shape.localName == "pic"
            else _one(props, A, "blipFill"))
    return _one(props, A, "xfrm"), _one(fill, A, "blip").getAttributeNS(R, "embed")


def _slide_parts(archive):
    top = minidom.parseString(archive.read("_rels/.rels")).documentElement
    main = next((item for item in _children(top, PR, "Relationship")
                 if item.getAttribute("Type") == R + "/officeDocument"), None)
    if main is None:
        raise ValueError("Missing the presentation package relationship")
    part = _target("", main)
    pres = minidom.parseString(archive.read(part)).documentElement
    rels = minidom.parseString(archive.read(_rels_path(part))).documentElement
    slides = _children(_one(pres, P, "sldIdLst"), P, "sldId")
    return [_target(part, _relationship(rels, slide.getAttributeNS(R, "id"), R + "/slide"))
            for slide in slides]


def _update_existing(archive, part, wrapper, rels, html, changes, inbound_count):
    choice = _one(wrapper, MC, "Choice")
    refs = choice.getElementsByTagNameNS(WE, "webextensionref")
    if len(refs) != 1:
        raise ValueError("Selected picture already belongs to a different alternate-content object")
    rid = refs[0].getAttributeNS(R, "id")
    ref = _relationship(rels, rid, WEB_REL)
    web_part = _target(part, ref)
    doc = minidom.parseString(archive.read(web_part))
    primary = _one(doc.documentElement, WE, "reference")
    if primary.getAttribute("id") != CATALOG_ID or primary.getAttribute("storeType") != "sdxcatalog":
        raise ValueError("Selected picture already belongs to a different Office content add-in")
    props = _one(doc.documentElement, WE, "properties")
    settings = [p for p in _children(props, WE, "property")
                if p.getAttribute("name") == "contentBlockHtml"]
    if len(settings) != 1:
        raise ValueError("Selected interactive block has no unique contentBlockHtml property")
    slide_refs = wrapper.ownerDocument.getElementsByTagNameNS(WE, "webextensionref")
    if sum(node.getAttributeNS(R, "id") == rid for node in slide_refs) == 1:
        if inbound_count[web_part] == 1:
            settings[0].setAttribute("value", json.dumps(html, ensure_ascii=True))
            changes[web_part] = _xml(doc)
            return True
        rels.removeChild(ref)
        inbound_count[web_part] -= 1
    # Duplicated slides may share a webextension. Detach this picture from the
    # old block, then allocate a private part and slide relationship below.
    return False


def _web_reference_counts(archive):
    counts = {}
    for rel_part in archive.namelist():
        if not rel_part.endswith(".rels") or "/_rels/" not in rel_part:
            continue
        source = rel_part.replace("/_rels/", "/")[:-5]
        root = minidom.parseString(archive.read(rel_part)).documentElement
        for rel in _children(root, PR, "Relationship"):
            if rel.getAttribute("Type") == WEB_REL and rel.getAttribute("TargetMode") != "External":
                target = _target(source, rel)
                counts[target] = counts.get(target, 0) + 1
    return counts


def _changes_for(archive, pages):
    content_types = minidom.parseString(archive.read("[Content_Types].xml"))
    changes = {}
    names = set(archive.namelist())
    slides = _slide_parts(archive)
    used_names = {name.casefold() for name in names}
    inbound = None

    selected = set()
    next_index = 1
    for row in pages:
        slide, html, name = row["slide"], row["html"], row.get("shape", "htmlArea")
        if type(slide) is not int or not 1 <= slide <= len(slides):
            raise ValueError(f"Slide number {slide!r} is outside 1..{len(slides)}")
        if slide in selected:
            raise ValueError(f"Slide {slide} appears more than once")
        if not isinstance(html, str) or not html.strip():
            raise ValueError(f"Slide {slide} has empty HTML")
        selected.add(slide)
        part = slides[slide - 1]
        doc = minidom.parseString(archive.read(part))
        tree = _one(_one(doc.documentElement, P, "cSld"), P, "spTree")
        shape, props, wrapper = _locate_shape(tree, name)
        rel_path = _rels_path(part)
        rels = minidom.parseString(archive.read(rel_path))
        root = rels.documentElement
        xfrm, image_id = _picture_image(shape)
        image = _target(part, _relationship(root, image_id, R + "/image"))
        if image not in names:
            raise ValueError(f"Slide {slide} references a missing poster image")
        if wrapper:
            if inbound is None:
                inbound = _web_reference_counts(archive)
            if _update_existing(archive, part, wrapper, root, html, changes, inbound):
                continue
            tree.replaceChild(shape, wrapper)
        folder = posixpath.join(posixpath.dirname(posixpath.dirname(part)), "webextensions")
        while True:
            web_part = f"{folder}/webextension{next_index}.xml"
            next_index += 1
            if web_part.casefold() not in used_names and _rels_path(web_part).casefold() not in used_names:
                break
        rel = _new_relationship(root, WEB_REL, posixpath.relpath(web_part, posixpath.dirname(part)))
        _wrap_shape(tree, shape, props, xfrm, rel.getAttribute("Id"))
        changes[part] = _xml(doc)
        changes[rel_path] = _xml(rels)
        web_rels = minidom.parseString(f'<Relationships xmlns="{PR}"/>')
        image_rel = _new_relationship(web_rels.documentElement, R + "/image", posixpath.relpath(image, folder))
        changes[web_part] = _web_part(html, image_rel.getAttribute("Id"))
        changes[_rels_path(web_part)] = _xml(web_rels)
        types_root = content_types.documentElement
        override = f"{types_root.prefix}:Override" if types_root.prefix else "Override"
        _add(types_root, CT, override, PartName="/" + web_part, ContentType=WEB_TYPE)
    if not selected:
        raise ValueError("Specify at least one HTML slide")
    if next_index > 1:
        changes["[Content_Types].xml"] = _xml(content_types)
    return changes


def add_native_slides(source, output, pages):
    """Embed HTML selected by 1-based presentation order. A source and output
    may be the same file. Pages is either {slide_number: html_text} or a list
    of {slide, html, shape?} records. HTML must contain its own resources.
    """
    source, output = Path(source), Path(output)
    if source.suffix.lower() != output.suffix.lower() or output.suffix.lower() not in (".pptx", ".pptm"):
        raise ValueError("Input and output must have matching .pptx or .pptm extensions")
    if isinstance(pages, Mapping):
        pages = [{"slide": slide, "html": html} for slide, html in pages.items()]
    temp_name = None
    try:
        with ZipFile(source) as archive:
            if len(set(archive.namelist())) != len(archive.infolist()):
                raise ValueError("Ambiguous duplicate part names in the presentation")
            changes = _changes_for(archive, pages)
            with tempfile.NamedTemporaryFile(prefix=".pphtml-", suffix=output.suffix,
                                             dir=output.parent, delete=False) as temp:
                temp_name = temp.name
            with ZipFile(temp_name, "w", compression=ZIP_DEFLATED) as result:
                result.comment = archive.comment
                for entry in archive.infolist():
                    if entry.filename in changes:
                        result.writestr(entry, changes.pop(entry.filename))
                    else:
                        with archive.open(entry) as src, result.open(entry, "w") as dest:
                            shutil.copyfileobj(src, dest)
                for name, data in changes.items():
                    result.writestr(name, data)
        os.replace(temp_name, output)
        keep_permissions(output)
        temp_name = None
    finally:
        if temp_name is not None:
            os.unlink(temp_name)


def _is_content_block(archive, web_part):
    try:
        root = minidom.parseString(archive.read(web_part)).documentElement
    except (KeyError, ExpatError):
        return False
    refs = _children(root, WE, "reference")
    return (len(refs) == 1 and refs[0].getAttribute("id") == CATALOG_ID
            and refs[0].getAttribute("storeType") == "sdxcatalog")


def _keep_prefixes(doc, shape, holders):
    """A picture that leaves its wrapper keeps the namespace prefixes that were declared on the wrapper."""
    used = set()
    for node in [shape] + list(shape.getElementsByTagName("*")):
        names = [node.nodeName] + [node.attributes.item(i).name for i in range(node.attributes.length)]
        used.update(name.split(":", 1)[0] for name in names if ":" in name and not name.startswith("xmlns:"))
    for holder in holders:
        for i in range(holder.attributes.length):
            attr = holder.attributes.item(i)
            prefix = attr.name[6:]
            if (attr.name.startswith("xmlns:") and prefix in used and not shape.hasAttribute(attr.name)
                    and doc.documentElement.getAttribute(attr.name) != attr.value):
                shape.setAttribute(attr.name, attr.value)


def _blocks_out(archive):
    """(parts written anew, parts that leave the package, number of blocks) for remove_native_slides."""
    changes, count, dropped_refs = {}, 0, {}
    slides = _slide_parts(archive)
    names = set(archive.namelist())
    for number, part in enumerate(slides, 1):
        if b"webextensionref" not in archive.read(part):
            continue
        doc = minidom.parseString(archive.read(part))
        tree = _one(_one(doc.documentElement, P, "cSld"), P, "spTree")
        rel_path = _rels_path(part)
        rels = minidom.parseString(archive.read(rel_path))
        found = 0
        for wrapper in _children(tree, MC, "AlternateContent"):
            choices = _children(wrapper, MC, "Choice")
            refs = choices[0].getElementsByTagNameNS(WE, "webextensionref") if len(choices) == 1 else []
            if len(refs) != 1:
                continue
            rid = refs[0].getAttributeNS(R, "id")
            ref = _relationship(rels.documentElement, rid, WEB_REL)
            web_part = _target(part, ref)
            if not _is_content_block(archive, web_part):
                continue    # another Office add-in on the slide: not ours to take out
            fallback = _children(wrapper, MC, "Fallback")
            shapes = [n for n in fallback[0].childNodes if n.nodeType == n.ELEMENT_NODE] if len(fallback) == 1 else []
            if not shapes:
                raise ValueError(f"Slide {number}: the content block has no picture to go back to")
            for shape in shapes:
                _keep_prefixes(doc, shape, (wrapper, fallback[0]))
                tree.insertBefore(shape, wrapper)
            tree.removeChild(wrapper)
            if not any(node.getAttributeNS(R, "id") == rid
                       for node in doc.getElementsByTagNameNS(WE, "webextensionref")):
                rels.documentElement.removeChild(ref)
                dropped_refs[web_part] = dropped_refs.get(web_part, 0) + 1
            found += 1
        if found:
            changes[part] = _xml(doc)
            changes[rel_path] = _xml(rels)
            count += found
    if not count:
        return {}, set(), 0
    inbound = _web_reference_counts(archive)
    gone, loose = set(), set()
    for web_part, dropped in dropped_refs.items():
        if inbound.get(web_part, 0) > dropped:
            continue    # a slide outside the show order still uses the block
        gone.add(web_part)
        web_rels = _rels_path(web_part)
        if web_rels in names:
            gone.add(web_rels)
            root = minidom.parseString(archive.read(web_rels)).documentElement
            loose.update(_target(web_part, rel) for rel in _children(root, PR, "Relationship")
                         if rel.getAttribute("TargetMode") != "External")
    # The picture of a block is the picture of its slide in a deck these builders made. One that only the
    # block used (PowerPoint writes its own after a save) would be left with nothing pointing at it.
    for rel_part in names:
        if not loose:
            break
        if not rel_part.endswith(".rels") or rel_part in gone:
            continue
        source = rel_part.replace("/_rels/", "/")[:-5] if "/_rels/" in rel_part else ""
        root = minidom.parseString(changes.get(rel_part) or archive.read(rel_part)).documentElement
        folder = posixpath.dirname(source)
        for rel in _children(root, PR, "Relationship"):
            if rel.getAttribute("TargetMode") != "External":
                loose.discard(posixpath.normpath(posixpath.join(folder, rel.getAttribute("Target"))).lstrip("/"))
    gone.update(loose & names)
    content_types = minidom.parseString(archive.read("[Content_Types].xml"))
    for override in _children(content_types.documentElement, CT, "Override"):
        if override.getAttribute("PartName").lstrip("/") in gone:
            content_types.documentElement.removeChild(override)
    changes["[Content_Types].xml"] = _xml(content_types)
    return changes, gone, count


def remove_native_slides(source, output):
    """Take the interactive content blocks out again: every htmlArea is the picture it was before
    add_native_slides, and the webextension parts leave the package. What is left is the deck for the Windows
    host alone, which opens without a message in every PowerPoint for Windows (see mac_path: a block that cannot
    start puts "cannot start because it isn't set up properly" over the page). Other Office add-ins on a slide
    stay.
    Source and output may be the same file. Returns the number of blocks taken out.
    """
    source, output = Path(source), Path(output)
    if source.suffix.lower() != output.suffix.lower() or output.suffix.lower() not in (".pptx", ".pptm"):
        raise ValueError("Input and output must have matching .pptx or .pptm extensions")
    temp_name = None
    try:
        with ZipFile(source) as archive:
            if len(set(archive.namelist())) != len(archive.infolist()):
                raise ValueError("Ambiguous duplicate part names in the presentation")
            changes, gone, count = _blocks_out(archive)
            with tempfile.NamedTemporaryFile(prefix=".pphtml-", suffix=output.suffix,
                                             dir=output.parent, delete=False) as temp:
                temp_name = temp.name
            with ZipFile(temp_name, "w", compression=ZIP_DEFLATED) as result:
                result.comment = archive.comment
                for entry in archive.infolist():
                    if entry.filename in gone:
                        continue
                    if entry.filename in changes:
                        result.writestr(entry, changes[entry.filename])
                    else:
                        with archive.open(entry) as src, result.open(entry, "w") as dest:
                            shutil.copyfileobj(src, dest)
        os.replace(temp_name, output)
        keep_permissions(output)
        temp_name = None
    finally:
        if temp_name is not None:
            os.unlink(temp_name)
    return count


def main():
    safe_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--remove", action="store_true",
                        help="take the content blocks out instead: the deck for Windows (no --pages)")
    parser.add_argument("--pages", type=Path,
                        help='UTF-8 JSON array of {"slide": 1, "html": "page.html", "shape": "htmlArea"}')
    parser.add_argument("--shim", action="store_true",
                        help="add the pptHtml API of the Windows host (no-op navigation) to every page")
    parser.add_argument("--fit", action="store_true",
                        help='show each page at its "canvas": [w, h] (default 1280x720), scaled to the block (no iframe)')
    args = parser.parse_args()
    if bool(args.pages) == args.remove:
        parser.error("give --pages or --remove")
    try:
        if args.remove:
            remove_native_slides(args.source, args.output)
            return
        rows = json.loads(args.pages.read_text(encoding="utf-8-sig"))
        if not isinstance(rows, list):
            raise ValueError("The page manifest must be an array")
        deck = uuid.uuid4().hex[:12]
        for row in rows:
            row["html"] = (args.pages.parent / row["html"]).read_text(encoding="utf-8-sig")
            if args.shim:
                row["html"] = add_shim(row["html"], f"{deck}:{row.get('slide', '')}")
            if args.fit:
                width, height = row.pop("canvas", None) or (1280, 720)
                row["html"] = fit_stage(row["html"], int(width), int(height))
        add_native_slides(args.source, args.output, rows)
    except (OSError, BadZipFile, ExpatError, KeyError, ValueError, TypeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
