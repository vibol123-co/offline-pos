import re, json
s = open('/home/claude/work/base.html').read()

def must(cond, msg):
    assert cond, msg

# ---------- 1. reduced motion + extra CSS ----------
EXTRA_CSS = """
:root{--bg:#F4F1ED;--card:#FFFFFF;--ink:#2E2A33;--line:#E4DFD9;--row:#FAF8F5;--mute:#7F7770;--track:#EEEBE7}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#17151B;--card:#22202A;--ink:#EEEAF2;--line:#3A3645;--row:#1D1B24;--mute:#A39FAE;--track:#34303E}}
:root[data-theme="dark"]{--bg:#17151B;--card:#22202A;--ink:#EEEAF2;--line:#3A3645;--row:#1D1B24;--mute:#A39FAE;--track:#34303E}
body{background:var(--bg)}
.paid{opacity:0}
@keyframes ring{0%{transform:scale(1);opacity:.55}100%{transform:scale(1.16,1.5);opacity:0}}
.ring{transform-box:fill-box;transform-origin:center;animation:ring 1.8s ease-out infinite}
[data-tap]:focus-visible,button:focus-visible{outline:2px solid #3450B0;outline-offset:2px}
@media (prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;transition:none!important}.paid{opacity:0}}
"""
must("</style>" in s, "style")
s = s.replace("</style>", "/*@@EXTRA@@*/</style>", 1)

# ---------- 2. payment toast: green +$45 text, rises and fades, no pill ----------
old_kf = "@keyframes paid{0%,48%{opacity:0;transform:translateY(8px)}54%,80%{opacity:1;transform:translateY(0)}86%,100%{opacity:0}}"
must(old_kf in s, "paid keyframes")
s = s.replace(old_kf, "@keyframes paid{0%,50%{opacity:0;transform:translateY(0)}53%{opacity:1;transform:translateY(0)}60%{opacity:1;transform:translateY(-2px)}72%{opacity:0;transform:translateY(-24px)}100%{opacity:0;transform:translateY(-24px)}}")
m = re.search(r'<g class="paid"><rect[^>]*/><path[^>]*/><text x="(\d+)" y="(\d+)"[^>]*>Paid by KHQR</text></g>', s)
must(m, "paid group")
s = s.replace(m.group(0), '<g class="paid" aria-hidden="true"><text x="450" y="312" font-size="22" font-weight="700" fill="#2F7D52" stroke="#FFFFFF" stroke-width="4" paint-order="stroke" stroke-linejoin="round" text-anchor="middle">+$45</text></g>')

# ---------- 3. crowded pre-order pills: stagger them further apart ----------
for k, dy in zip(["#1052", "#1055", "#1058", "#1061"], [0, 6, 12, 18]):
    if dy == 0: continue
    i = s.index(">" + k + "</text>")
    g0 = s.rindex('<g data-tap="1" style="cursor: pointer">', 0, i)
    g1 = s.index("</g></g>", i) + len("</g></g>")
    blk = s[g0:g1]
    nb = re.sub(r'<line ([^>]*?)y2="([\d.]+)"', lambda mm: f'<line {mm.group(1)}y2="{float(mm.group(2))+dy:g}"', blk, 1)
    nb = nb.replace('<g><rect', f'<g transform="translate(0 {dy})"><rect', 1)
    s = s[:g0] + nb + s[g1:]
s = s.replace('<text x="305" y="643" font-size="13" fill="#7F7770" text-anchor="middle">Entrance</text>', '<text x="262" y="636" font-size="13" fill="#7F7770" text-anchor="middle">Entrance</text>')

# ---------- 4. bottleneck: pulsing outline on the Decorating call-out ----------
bn = '<g class="pop" style="animation-duration:3s"><rect x="754" y="250" width="178" height="36" rx="18" fill="#141B45"/>'
must(bn in s, "bottleneck")
s = s.replace(bn, '<g class="pop" style="animation-duration:3s"><rect class="ring" x="754" y="250" width="178" height="36" rx="18" fill="none" stroke="#141B45" stroke-width="2.5"/><rect x="754" y="250" width="178" height="36" rx="18" fill="#141B45"/>')

# ---------- 5. data-driven orders (sample data) ----------
a = s.index('<div data-tap="1" style="display: flex; gap: 12px; align-items: center; padding: 10px 14px')
b = s.index('<div style="padding: 12px 14px; border-radius: 12px; background: #E9EEFB')
s = s[:a] + '<div id="orders-list" style="display: flex; flex-direction: column; gap: 10px"></div>' + s[b:]
# pickups panel rows -> container
a = s.index('<div data-tap="1" style="display: flex; justify-content: space-between; align-items: center; gap: 8px; cursor: pointer"><span style="font-size: 13px; color: #2E2A33">15:00')
b = s.index('</div><div style="padding: 12px 14px; border-radius: 12px; background: #FFFFFF; border: 1px solid #E4DFD9; display: flex; flex-direction: column; gap: 9px">', a)
s = s[:a] + '<div id="pickups-list" style="display: flex; flex-direction: column; gap: 6px"></div>' + s[b:]
# TV rows -> container
a = s.index('<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; color: #2E2A33"><span style="display: inline-flex')
b = s.index('</div></div></aside>')
s = s[:a] + '<div id="tv-list" style="display: flex; flex-direction: column; gap: 7px"></div>' + s[b:]

# stock-room card under the TV preview (fills the empty space)
s = s.replace('</div></div></aside>', '</div></div><div id="stock-card" style="padding: 12px 14px; border-radius: 12px; background: #FFFFFF; border: 1px solid #E4DFD9; display: flex; flex-direction: column; gap: 6px"><div style="display: flex; justify-content: space-between; align-items: center"><span style="font-size: 14px; font-weight: 700; color: #2E2A33">Stock room</span><span style="font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: #E9EEFB; color: #24398A">2 items low</span></div><div id="stock-list" style="display: flex; flex-direction: column; gap: 4px"></div></div></aside>', 1)

# ---------- 6. accessibility hooks ----------
s = s.replace('<aside style="width: 400px', '<aside aria-label="Orders and station load" style="width: 400px', 1)
m = re.search(r'<svg ', s[s.index('</style>'):])
i = s.index('</style>') + m.start()
s = s[:i] + '<svg role="group" aria-label="Isometric bakery kitchen. Stations: new order, confirmed, baking, decorating, ready, delivery." ' + s[i+5:]
s = s.replace('<button type="button" title="" style="display: inline-flex', '<button type="button" id="sync" aria-live="polite" title="Tap to preview offline" style="display: inline-flex', 1)
s = s.replace('<span style="width: 8px; height: 8px; border-radius: 4px; background: #3450B0"></span>Synced 15:02 with Google Sheet</button>', '<span id="sync-dot" style="width: 8px; height: 8px; border-radius: 4px; background: #3450B0"></span><span id="sync-text">Synced 15:02 with Google Sheet</span></button>', 1)
# viewport + stage + zoom controls + card ids
s = s.replace('overflow: hidden; position: relative; touch-action: none; cursor: grab', 'overflow: hidden; position: relative; touch-action: none; cursor: grab" id="vp', 1)
s = s.replace('<div style="width: 1122px; height: 866px; transform-origin: 0 0; transform: translate(0px, 0px) scale(1)">', '<div id="stage" style="width: 1122px; height: 866px; transform-origin: 0 0; transform: translate(0px, 0px) scale(1)">', 1)
must('id="stage"' in s and 'id="vp"' in s, "stage/vp")
s = s.replace('aria-label="Zoom out"', 'id="zout" aria-label="Zoom out"', 1).replace('aria-label="Zoom in"', 'id="zin" aria-label="Zoom in"', 1)
s = s.replace('color: #2E2A33">100%</span>', 'color: #2E2A33" id="zpct" aria-live="polite">100%</span>', 1)
s = s.replace('<button type="button" style="height: 36px; padding: 0 14px', '<button type="button" id="zfit" aria-label="Reset zoom" style="height: 36px; padding: 0 14px', 1)
s = s.replace('<div data-tap="1" style="position: absolute; left: 16px; top: 16px; width: 330px', '<div id="card" role="dialog" aria-label="Order details" data-tap="1" style="position: absolute; left: 16px; top: 16px; width: 330px', 1)
s = s.replace('aria-label="Close details"', 'id="card-close" aria-label="Close details"', 1)

# ---------- 7. colour tokens for the page chrome (scene SVG keeps its own colours) ----------
svg0 = s.index('<svg role="group"'); svg1 = s.index('</svg>', svg0) + 6
pre, scene, post = s[:svg0], s[svg0:svg1], s[svg1:]
def tok(t):
    t = t.replace('background: #2E2A33; display: flex; flex-direction: column; gap: 6px', 'background: @@TV@@; display: flex; flex-direction: column; gap: 6px')
    t = t.replace('padding: 10px 12px; border-radius: 8px; background: #FFFFFF', 'padding: 10px 12px; border-radius: 8px; background: @@TVW@@')
    for hexv, var in [('#F4F1ED','--bg'),('#E4DFD9','--line'),('#FAF8F5','--row'),('#EEEBE7','--track')]:
        t = t.replace(hexv, f'var({var})')
    t = t.replace('background: #FFFFFF', 'background: var(--card)')
    t = re.sub(r'(?<![\w-])color: #2E2A33', 'color: var(--ink)', t)
    t = t.replace('color: #7F7770', 'color: var(--mute)')
    t = t.replace('@@TV@@', '#2E2A33').replace('@@TVW@@', '#FFFFFF')
    return t
pre = tok(pre); post = tok(post)
# the scene's own viewport colour stays light so the voxel art keeps its look
s = pre + scene + post
s = s.replace('/*@@EXTRA@@*/', EXTRA_CSS + '/*@@UCLS@@*/')
s = s.replace('background: var(--bg);', 'background: #F4F1ED;', 0)
s = s.replace('padding: 28px; background: var(--bg)', 'padding: 28px; background: var(--bg)')
s = s.replace('background: #FBF9F6', 'background: #FBF9F6')

# ---------- 8. JS: sample data, rendering, details, zoom/pan, sync preview ----------
JS = r"""
<script>
(function(){
var ORDERS=[
 {id:'1048',name:'2-tier birthday cake',sub:'just now',status:'New',bar:'#A9BCF3',bg:'#A9BCF3',fg:'#1E2B5E',who:'Customer M.R.',ini:'M.R.',when:'now',lines:['Chocolate and salted caramel','Note: name in gold','Pickup 18:00 at the counter','Paid $45 by KHQR']},
 {id:'1044',name:'Kampot pepper caramel',sub:'18 min in oven',status:'Baking',bar:'#6683E0',bg:'#6683E0',fg:'#FFFFFF',who:'Customer T.N.',ini:'T.N.',when:'16:30',lines:['Single tier, 20 cm','Note: none','Pickup 16:30 at the counter','Paid $32 by KHQR']},
 {id:'1042',name:'Rose wedding cake',sub:'icing, 25 min',status:'Decorating',bar:'#4B67CC',bg:'#3450B0',fg:'#FFFFFF',who:'Customer A.H.',ini:'A.H.',when:'17:00',lines:['3 tiers, rose and lychee','Note: fresh roses on top','Delivery 17:00','Deposit $60 paid by KHQR']},
 {id:'1038',name:'Mondulkiri honey tart',sub:'waiting 6 min',status:'Ready',bar:'#3450B0',bg:'#24398A',fg:'#FFFFFF',who:'Customer S.O.',ini:'S.O.',when:'now',lines:['6 slices, honey and walnut','Note: gift box','Pickup now at the shelf','Paid $18 in cash']}
];
var PREORDERS=[
 {id:'1052',name:'Wedding cake',status:'Late 3 min',bg:'#141B45',fg:'#FFFFFF',who:'Customer S.K.',ini:'S.K.',when:'15:00',today:true,late:true,table:1,lines:['2 tiers, vanilla and pandan','Note: no nuts, gold leaf','Pickup 15:00 at table 1','Deposit $40 paid by KHQR']},
 {id:'1055',name:'Birthday cake',status:'Today 17:30',bg:'#24398A',fg:'#FFFFFF',who:'Customer D.P.',ini:'D.P.',when:'17:30',today:true,table:2,lines:['1 tier, chocolate and Kampot pepper','Note: candles, message Happy 30th','Pickup 17:30 at table 2','Deposit $20 paid in cash']},
 {id:'1058',name:'Fruit tart',status:'Tomorrow 10:00',bg:'#6683E0',fg:'#FFFFFF',who:'Customer R.C.',ini:'R.C.',when:'Tomorrow 10:00',table:3,lines:['Mango and passion fruit, 24 cm','Note: less sugar','Pickup at table 3','Paid in full, $28']},
 {id:'1061',name:'Celebration cake',status:'Sat 20 Dec',bg:'#6683E0',fg:'#FFFFFF',who:'Customer L.V.',ini:'L.V.',when:'Sat 20 Dec',table:4,lines:['2 tiers, lychee and rose','Note: gold number 50','Pickup at table 4','Deposit $50 paid by KHQR']}
];
var TV=['1052','1055','1038'];
var STOCK=[['Vanilla pods','4 left'],['Cake boxes, 12 inch','6 left']];
var byId={};ORDERS.concat(PREORDERS).forEach(function(o){byId[o.id]=o});
function el(tag,css,txt,attrs){var e=document.createElement(tag);if(css)e.style.cssText=css;if(txt!=null)e.textContent=txt;for(var k in(attrs||{}))e.setAttribute(k,attrs[k]);return e}
function tap(e,id){e.setAttribute('data-tap','1');e.setAttribute('data-id',id);e.setAttribute('role','button');e.setAttribute('tabindex','0');e.setAttribute('aria-label','Order #'+id+' details')}
var list=document.getElementById('orders-list');
ORDERS.forEach(function(o){
 var r=el('div','display:flex;gap:12px;align-items:center;padding:10px 14px;border-radius:10px;background:var(--row);border:1px solid var(--line);cursor:pointer');tap(r,o.id);
 r.appendChild(el('span','width:4px;align-self:stretch;border-radius:2px;background:'+o.bar));
 var c=el('div','flex:1;display:flex;flex-direction:column;gap:2px');
 var t=el('span','font-size:14px;font-weight:700;color:var(--ink)','#'+o.id+' ');t.appendChild(el('span','font-weight:500',o.name));
 c.appendChild(t);c.appendChild(el('span','font-size:12px;color:var(--mute)',o.sub));r.appendChild(c);
 r.appendChild(el('span','font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:'+o.bg+';color:'+o.fg,o.status));
 list.appendChild(r)});
var pk=document.getElementById('pickups-list');
PREORDERS.filter(function(o){return o.today}).forEach(function(o){
 var r=el('div','display:flex;justify-content:space-between;align-items:center;gap:8px;cursor:pointer');tap(r,o.id);
 r.appendChild(el('span','font-size:13px;color:#2E2A33',o.when+', #'+o.id+' '+o.name+', table '+o.table));
 if(o.late)r.appendChild(el('span','flex:none;font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:#141B45;color:#FFFFFF',o.status));
 pk.appendChild(r)});
var tv=document.getElementById('tv-list');
TV.forEach(function(id){var o=byId[id];
 var r=el('div','display:flex;align-items:center;gap:10px;font-size:13px;color:#2E2A33');
 r.appendChild(el('span','display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:15px;background:#E9EEFB;color:#24398A;font-size:11px;font-weight:700',o.ini));
 r.appendChild(el('span','flex:1;font-weight:700','#'+o.id));r.appendChild(el('span','color:#7F7770',o.when));tv.appendChild(r)});
var sl=document.getElementById('stock-list');
STOCK.forEach(function(x){var r=el('div','display:flex;justify-content:space-between;font-size:13px;color:var(--ink)');r.appendChild(el('span',null,x[0]));r.appendChild(el('span','color:var(--mute)',x[1]));sl.appendChild(r)});
// scene pills and the pickups list need the same hooks
document.querySelectorAll('svg [data-tap]').forEach(function(g){var m=/#(\d{4})/.exec(g.textContent);if(m){tap(g,m[1])}});

// ---- order detail card
var card=document.getElementById('card'),spans=card.querySelectorAll('span');
function openCard(id){var o=byId[id];if(!o)return;
 spans[0].textContent='#'+o.id+' '+o.name;spans[1].textContent=o.status;spans[1].style.background=o.bg;spans[1].style.color=o.fg;
 spans[2].textContent=o.who;spans[3].textContent=o.lines[0];spans[4].textContent=o.lines[1];spans[5].textContent=o.lines[2];spans[6].textContent=o.lines[3];
 card.style.display='flex';card.querySelector('button').focus()}
function closeCard(){card.style.display='none'}
document.getElementById('card-close').addEventListener('click',closeCard);
addEventListener('keydown',function(e){if(e.key==='Escape')closeCard();if((e.key==='Enter'||e.key===' ')&&e.target.getAttribute&&e.target.getAttribute('data-id')){e.preventDefault();openCard(e.target.getAttribute('data-id'))}});
document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-id]');if(t&&!moved)openCard(t.getAttribute('data-id'))});

// ---- zoom and pan
var vp=document.getElementById('vp'),stage=document.getElementById('stage'),pct=document.getElementById('zpct');
var W=1122,H=866,st={z:1,x:0,y:0},drag=null,moved=false;
function clamp(z,x,y){z=Math.min(3,Math.max(1,z));return{z:Math.round(z*100)/100,x:Math.min(0,Math.max(W-W*z,x)),y:Math.min(0,Math.max(H-H*z,y))}}
function apply(n){st=n;stage.style.transform='translate('+st.x+'px,'+st.y+'px) scale('+st.z+')';pct.textContent=Math.round(st.z*100)+'%'}
function zoomAt(f,mx,my){var k=Math.min(3,Math.max(1,st.z*f))/st.z;apply(clamp(st.z*k,mx-(mx-st.x)*k,my-(my-st.y)*k))}
function scaleK(){return vp.getBoundingClientRect().width/vp.offsetWidth}
document.getElementById('zin').addEventListener('click',function(){zoomAt(1.25,W/2,H/2)});
document.getElementById('zout').addEventListener('click',function(){zoomAt(.8,W/2,H/2)});
document.getElementById('zfit').addEventListener('click',function(){apply({z:1,x:0,y:0})});
vp.addEventListener('wheel',function(e){e.preventDefault();var r=vp.getBoundingClientRect(),k=scaleK();zoomAt(e.deltaY<0?1.12:1/1.12,(e.clientX-r.left)/k,(e.clientY-r.top)/k)},{passive:false});
vp.addEventListener('pointerdown',function(e){if(e.target.closest('button,#card'))return;moved=false;drag={x:e.clientX,y:e.clientY,sx:st.x,sy:st.y,k:scaleK()}});
vp.addEventListener('pointermove',function(e){if(!drag)return;var dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.abs(dx)+Math.abs(dy)>4)moved=true;if(moved)apply(clamp(st.z,drag.sx+dx/drag.k,drag.sy+dy/drag.k))});
function end(){drag=null;setTimeout(function(){moved=false},0)}
vp.addEventListener('pointerup',end);vp.addEventListener('pointerleave',end);

// ---- sync pill preview (offline demo, not a real connection)
var off=false,sy=document.getElementById('sync'),st1=document.getElementById('sync-text'),sd=document.getElementById('sync-dot');
sy.addEventListener('click',function(){off=!off;st1.textContent=off?'Offline, 3 sales saved here':'Synced 15:02 with Google Sheet';
 sy.style.background=off?'#24398A':'var(--card)';sy.style.color=off?'#FFFFFF':'var(--ink)';sy.style.borderColor=off?'#24398A':'var(--line)';sd.style.background=off?'#F2B8CB':'#3450B0';sy.title=off?'Preview: tap to reconnect':'Tap to preview offline'});
})();
</script>
"""
s = s.replace('</body>', JS + '</body>', 1)

# ---------- 9. repeated inline styles -> CSS classes (chrome only, scene untouched) ----------
from collections import Counter
sv0 = s.index('<svg role="group"'); sv1 = s.index('</svg>', sv0) + 6
head, scn, tail = s[:sv0], s[sv0:sv1], s[sv1:]
def tags(t):
    return re.finditer(r'<(?!script)(\w+)((?:\s[^<>]*?)?)\sstyle="([^"]*)"([^<>]*)>', t)
cnt = Counter()
for t in (head, tail):
    for m in tags(t):
        if 'class=' not in (m.group(2) + m.group(4)):
            cnt[m.group(3)] += 1
names = {st: f"u{i}" for i, (st, n) in enumerate(cnt.most_common()) if n >= 2}
def sub(t):
    def r(m):
        st = m.group(3)
        if st in names and 'class=' not in (m.group(2) + m.group(4)):
            return f'<{m.group(1)}{m.group(2)} class="{names[st]}"{m.group(4)}>'
        return m.group(0)
    return re.sub(r'<(?!script)(\w+)((?:\s[^<>]*?)?)\sstyle="([^"]*)"([^<>]*)>', r, t)
head, tail = sub(head), sub(tail)
css = "".join(f".{c}{{{st}}}" for st, c in names.items())
head = head.replace('/*@@UCLS@@*/', css)
s = head + scn + tail
print("classes", len(names), "inline style attrs left:", s.count('style="'))

open('/home/claude/work/patched.html', 'w').write(s)
print("ok", len(s))
