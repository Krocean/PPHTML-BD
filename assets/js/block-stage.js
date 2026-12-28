/* The canvas of a page in a content block: the page is laid out for W x H pixels and scaled to the block. Measured in PowerPoint
   for Mac 16.115 (references/mac-powerpoint.md). No iframe: PowerPoint replaces a block that adds one. */
(function(W,H,A){var d=document.documentElement,last="",S=1,X=0,Y=0,i,bo;
// PowerPoint for Mac writes the page into its own document, whose html already has a class ("html-style"):
// the page's own attributes of <html> and <body> are dropped where one of that name is there (HTML parser
// rule), and a free page (<html class="ph-free">) had the kit's frame and white background over its own.
// They are put back: class names and style declarations added, the other attributes set to the page's values.
function own(e,l){var k,j,n,v,c;if(!e||!l||e.__pphtmlOwn){return;}e.__pphtmlOwn=1;for(k=0;k<l.length;k++){n=l[k][0];v=l[k][1];
try{if(n==="class"){c=v.split(/\s+/);for(j=0;j<c.length;j++){if(c[j]){e.classList.add(c[j]);}}}
else if(n==="style"){if(e.getAttribute("style")!==v){e.style.cssText+=";"+v;}}
else if(e.getAttribute(n)!==v){e.setAttribute(n,v);}}catch(x){}}}
own(d,A.html);own(document.body,A.body);
if(!document.body&&window.MutationObserver){bo=new MutationObserver(function(){if(document.body){own(document.body,A.body);bo.disconnect();}});bo.observe(d,{childList:true});}
document.addEventListener("DOMContentLoaded",function(){own(document.body,A.body);});
// <body onload>: window.onload is the page's own handler then, whoever put the attribute there (block-shim.js calls
// it once for a page that got no load event).
for(i=0;A.body&&i<A.body.length;i++){if(A.body[i][0]==="onload"){window.__pphtmlOnload=1;}}
// The real viewport from the getters saved before the page is shown its canvas (as in the Windows host).
// In PowerPoint for Mac 16.115 the root's clientWidth/Height gave a wrong scale.
function real(n){var o=Object.getOwnPropertyDescriptor(window,n)||Object.getOwnPropertyDescriptor(Window.prototype,n);
return o&&o.get?function(){return o.get.call(window);}:function(){return 0;};}
var rw=real("innerWidth"),rh=real("innerHeight");
try{Object.defineProperty(window,"innerWidth",{configurable:true,get:function(){return W;}});
Object.defineProperty(window,"innerHeight",{configurable:true,get:function(){return H;}});}catch(e){}
// A canvas that follows the pixel ratio: pixels of the screen per canvas px, at most two (see page-head.js). PowerPoint
// zooms the block to the screen, which the ratio of the browser does not tell.
var rd=real("devicePixelRatio");try{Object.defineProperty(window,"devicePixelRatio",{configurable:true,get:function(){
return Math.max(1,Math.min(2,rd()*Math.max(S,Math.min(screen.width/1280,screen.height/720))));}});}catch(e){}
// The page lives in its canvas: pointer positions, element boxes, hit tests and the viewport size read in
// canvas px, as in the Windows host (its zoom keeps CSS px). The kit's corner tool bar and pen need this.
// The getter is looked up the prototype chain (WebKit keeps pageX / pageY on UIEvent) and set on o.
function get(o,n,f){var s=o,p;while(s&&!(p=Object.getOwnPropertyDescriptor(s,n))){s=Object.getPrototypeOf(s);}if(p&&p.get&&p.configurable){
Object.defineProperty(o,n,{configurable:true,enumerable:p.enumerable,get:function(){return f(p.get.call(this),this);}});}}
function call(o,n,f){var m=o&&o[n];if(typeof m==="function"){o[n]=function(){return f(m,this,arguments);};}}
function cx(v,t){return t.isTrusted===false?v:(v-X)/S;}
function cy(v,t){return t.isTrusted===false?v:(v-Y)/S;}
function cd(v,t){return t.isTrusted===false?v:v/S;}
// pageX / pageY add the body's scroll when the body scrolls in the canvas (below).
function px(v,t){return t.isTrusted===false?v:cx(v,t)+sl("scrollLeft");}
function py(v,t){return t.isTrusted===false?v:cy(v,t)+sl("scrollTop");}
var M=window.MouseEvent&&MouseEvent.prototype,T=window.Touch&&Touch.prototype;
for(i=0;i<2;i++){get(M,["clientX","x"][i],cx);get(M,["clientY","y"][i],cy);}
get(M,"pageX",px);get(M,"pageY",py);get(M,"movementX",cd);get(M,"movementY",cd);
get(T,"clientX",cx);get(T,"clientY",cy);get(T,"pageX",px);get(T,"pageY",py);
function box(r){if(S===1&&X===0){return r;}var x=(r.left-X)/S,y=(r.top-Y)/S,w=r.width/S,h=r.height/S;
return window.DOMRect?new DOMRect(x,y,w,h):{x:x,y:y,left:x,top:y,width:w,height:h,right:x+w,bottom:y+h};}
function rect(m,t,a){return box(m.apply(t,a));}
function rects(m,t,a){var l=m.apply(t,a),o=[],k;if(S===1&&X===0){return l;}
for(k=0;k<l.length;k++){o.push(box(l[k]));}o.item=function(k){return o[k]||null;};return o;}
function at(m,t,a){var q=[].slice.call(a);q[0]=q[0]*S+X;q[1]=q[1]*S+Y;return lift(m.apply(t,q));}
// A modal dialog's backdrop (below) answers as its dialog, as ::backdrop does.
function lift(r){var o,k,e;if(r&&r.__pphtmlDialog){return r.__pphtmlDialog;}if(!Array.isArray(r)){return r;}
o=[];for(k=0;k<r.length;k++){e=r[k]&&r[k].__pphtmlDialog||r[k];if(o.indexOf(e)<0){o.push(e);}}return o;}
var P=[Element.prototype,window.Range&&Range.prototype];
for(i=0;i<2;i++){call(P[i],"getBoundingClientRect",rect);call(P[i],"getClientRects",rects);}
P=["elementFromPoint","elementsFromPoint","caretRangeFromPoint","caretPositionFromPoint"];
for(i=0;i<4;i++){call(Document.prototype,P[i],at);}
call(window.SVGGraphicsElement&&SVGGraphicsElement.prototype,"getScreenCTM",function(m,t,a){var r=m.apply(t,a);
if(r&&!(S===1&&X===0)){try{r.a/=S;r.b/=S;r.c/=S;r.d/=S;r.e=(r.e-X)/S;r.f=(r.f-Y)/S;}catch(e){}}return r;});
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
// Has <html> no height on the page itself? A height of <body> in % is none then (block-shim.js asks).
window.__pphtmlAuto=function(){var h=d.style.getPropertyValue("height"),r;if(!mine()||!d.computedStyleMap){return false;}
sheet.disabled=true;d.style.removeProperty("height");r=String(d.computedStyleMap().get("height"));sheet.disabled=false;d.style.setProperty("height",h,"important");return r==="auto";};
// Can the document still be scrolled that way (1 down, -1 up)? For the keys (keys.js).
window.__pphtmlRoom=function(v){var b=document.body;if(!b||!/y/.test(on()?want:wish())){return false;}
return v<0?on()&&b.scrollTop>2:!on()||b.scrollTop+port("Height")<b.scrollHeight-2;};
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
P=["scrollTo","scroll"];
for(i=0;i<2;i++){pass(window,P[i],function(){return true;});
pass(EP,P[i],function(t){return t===d||t===document.body&&quirks()&&!on();});}
// WebKit moves by less than it is told to where PowerPoint zooms the block (630 px were 595): from place to place instead.
function by(o,x,y){o.scrollBy=function(a,b){var m=a&&typeof a==="object"?a:{left:a,top:b};
this.scrollTo({left:this[x]+(+m.left||0),top:this[y]+(+m.top||0),behavior:m.behavior});};}
by(window,"scrollX","scrollY");by(EP,"scrollLeft","scrollTop");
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
// In a show that fills the screen the block reaches a pixel over the slide on every side (block-shim.js).
function fit(){plain();var vw=rw(),vh=rh();if(!vw){return;}
var y=window.__pphtmlEdge?window.__pphtmlEdge():0,s=(vw-2*y)/W;if(vh&&vh<H*s){s=vh/H;}
var x=(vw-W*s)/2,t="translate("+x+"px,"+y+"px) scale("+s+")";S=s;X=x;Y=y;window.__pphtmlFit=[vw,vh,s];
// Inline !important: a page rule such as html.html-style{width:100%!important} outranks the
// style element above by specificity (the Mac example had one; run 9 scaled it twice).
// Set again when the page has rewritten the root's inline style (style.cssText="...").
if(t!==last||d.style.getPropertyPriority("transform")!=="important"){last=t;var p={width:W+"px",height:H+"px","min-width":"0","max-width":"none",
"min-height":"0","max-height":"none",margin:"0",overflow:"hidden","transform-origin":"0 0",transform:t};
for(var k in p){d.style.setProperty(k,p[k],"important");}}}
fit();addEventListener("resize",fit);if(window.visualViewport){visualViewport.addEventListener("resize",fit);}
document.addEventListener("DOMContentLoaded",fit);addEventListener("load",fit);setInterval(function(){fit();sweep();watch();},500);
})(__SIZE__,__OWN__);
