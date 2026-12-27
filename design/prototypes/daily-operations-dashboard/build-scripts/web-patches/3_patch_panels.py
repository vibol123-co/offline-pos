s = open('/home/claude/work/patched2.html').read()
def must(c, m): assert c, m

# move the bay sign away from the "Delivery pickup" label
import sys
sys.path.insert(0, '/home/claude/proj/bakery-live-kitchen/build-scripts')
from make_directions import Iso
I = Iso(482, 178, 12.8)
old = I.box(32.2, 43.4, 0, 0.25, 0.25, 2.4, "#8E9096") + I.box(31.9, 43.3, 2.4, 0.9, 0.15, 0.9, "#3450B0")
must(old in s, "sign")
s = s.replace(old, I.box(44.4, 43.4, 0, 0.25, 0.25, 2.4, "#8E9096") + I.box(44.1, 43.3, 2.4, 0.9, 0.15, 0.9, "#3450B0"), 1)

# sample data fixes: today is Sat 19 Dec, so tomorrow is Sun 20 Dec
must("'Sat 20 Dec'" in s, "date strings")
s = s.replace("'Sat 20 Dec'", "'Mon 21 Dec'")

NEW = r"""
// ---- pre-order board + kitchen TV panels (open from the scene or the right panel)
var TIMES={'1052':'15:00','1055':'17:30','1058':'10:00','1061':'12:00'};
var DAYS={today:['Today','at tables'],tomorrow:['Tomorrow','Sun 20 Dec'],later:[ 'Mon 21 Dec','']};
PREORDERS.forEach(function(o){o.time=TIMES[o.id];o.day=o.today?'today':(o.id==='1058'?'tomorrow':'later')});
var panel=el('div','position:absolute;inset:0;background:rgba(20,18,26,.5);display:none;align-items:center;justify-content:center;z-index:6;padding:24px;box-sizing:border-box',null,{id:'panel',role:'dialog','aria-modal':'true'});
vp.appendChild(panel);
function closePanel(){panel.style.display='none';panel.textContent=''}
function openPanel(kind){
 panel.textContent='';var box=el('div','width:100%;max-width:'+(kind==='tv'?'820px':'760px')+';max-height:100%;overflow:auto;border-radius:20px;padding:22px;box-sizing:border-box;background:'+(kind==='tv'?'#2E2A33':'var(--card)')+';color:'+(kind==='tv'?'#FFFFFF':'var(--ink)')+';cursor:default');
 var head=el('div','display:flex;align-items:center;gap:12px;margin-bottom:16px');
 if(kind==='tv'){var d=el('span','width:11px;height:11px;border-radius:6px;background:#E5484D');d.className='rblink';head.appendChild(d);head.appendChild(el('span','font-size:18px;font-weight:700','Kitchen TV, live'));head.appendChild(el('span','flex:1;text-align:right;font-size:12px;color:#C9D4F5','Today, 15:03 · initials only'))}
 else{head.appendChild(el('span','font-size:20px;font-weight:700','Pre-order board'));head.appendChild(el('span','flex:1;text-align:right;font-size:12px;color:var(--mute)','4 pre-orders, by pickup date'))}
 var x=el('button','width:36px;height:36px;border-radius:18px;border:1px solid '+(kind==='tv'?'#55525A':'var(--line)')+';background:transparent;color:inherit;font-size:20px;cursor:pointer','\u00d7',{type:'button','aria-label':'Close'});x.addEventListener('click',closePanel);head.appendChild(x);box.appendChild(head);
 if(kind==='board'){
  var g=el('div','display:grid;grid-template-columns:repeat(3,1fr);gap:12px');
  ['today','tomorrow','later'].forEach(function(k){
   var col=el('div','border-radius:14px;padding:12px;min-height:260px;background:'+(k==='today'?'#E9EEFB':'var(--row)')+';display:flex;flex-direction:column;gap:10px');
   var h=el('div','display:flex;justify-content:space-between;align-items:baseline');h.appendChild(el('span','font-size:15px;font-weight:700;color:'+(k==='today'?'#24398A':'var(--ink)'),DAYS[k][0]));h.appendChild(el('span','font-size:12px;color:'+(k==='today'?'#24398A':'var(--mute)'),DAYS[k][1]));col.appendChild(h);
   PREORDERS.filter(function(o){return o.day===k}).forEach(function(o){
    var c=el('div','background:#FFFFFF;color:#2E2A33;border:1px solid #E4DFD9;border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:6px;cursor:pointer');tap(c,o.id);
    var r1=el('div','display:flex;justify-content:space-between;align-items:center');r1.appendChild(el('span','font-size:14px;font-weight:700','#'+o.id));
    if(o.late)r1.appendChild(el('span','font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:#141B45;color:#FFFFFF','Late 3 min'));else r1.appendChild(el('span','font-size:12px;color:#7F7770',o.time));c.appendChild(r1);
    var r2=el('div','display:flex;justify-content:space-between;font-size:13px');r2.appendChild(el('span',null,o.name));if(o.late)r2.appendChild(el('span','color:#7F7770',o.time));c.appendChild(r2);
    var r3=el('div','display:flex;align-items:center;gap:8px');r3.appendChild(el('span','display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:13px;background:#E9EEFB;color:#24398A;font-size:9px;font-weight:700',o.ini));
    if(o.table&&o.day==='today')r3.appendChild(el('span','font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;border:1px solid #D9DEEE','Table '+o.table));c.appendChild(r3);col.appendChild(c)});
   g.appendChild(col)});
  box.appendChild(g);box.appendChild(el('div','font-size:12px;color:var(--mute);margin-top:12px','Only orders due today sit at a table. The rest wait here until their day.'));
 } else {
  function card(t){var c=el('div','background:#FFFFFF;color:#2E2A33;border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:8px');c.appendChild(el('span','font-size:11px;font-weight:700;letter-spacing:.04em;color:#7F7770',t));return c}
  var g2=el('div','display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:12px');
  var a=el('div','display:flex;flex-direction:column;gap:12px');
  var s1=card("TODAY'S SALES");s1.appendChild(el('span','font-size:38px;font-weight:700','$1,284'));s1.appendChild(el('span','font-size:13px;font-weight:600;color:#2F7D52','+12% vs last Saturday'));a.appendChild(s1);
  var s2=card('KPIS');[['Orders today','38','#2E2A33'],['Avg prep time','42 min','#2E2A33'],['On-time pickup','94%','#2F7D52'],['Late now','1','#E5484D']].forEach(function(k,i){var r=el('div','display:flex;justify-content:space-between;font-size:14px;padding:5px 0;border-top:'+(i?'1px solid #E4DFD9':'none'));r.appendChild(el('span',null,k[0]));var v=el('span','font-weight:700;color:'+k[2],k[1]);if(i===3)v.className='rblink';r.appendChild(v);s2.appendChild(r)});a.appendChild(s2);
  var b=card('BEST SELLING TODAY');[['Kampot pepper caramel',14],['Rose wedding cake',6],['Mondulkiri honey tart',5],['Fruit tart',4],['Birthday cake',3]].forEach(function(k,i){var r=el('div','display:flex;flex-direction:column;gap:4px;margin-top:6px');var t=el('div','display:flex;justify-content:space-between;font-size:13px');t.appendChild(el('span',null,k[0]));t.appendChild(el('span','font-weight:700',String(k[1])));r.appendChild(t);var tr=el('div','height:8px;border-radius:4px;background:#EEEBE7');tr.appendChild(el('div','height:8px;border-radius:4px;width:'+Math.round(k[1]/14*100)+'%;background:'+(i?'#A9BCF3':'#3450B0')));r.appendChild(tr);b.appendChild(r)});
  var n=card('NEXT PICKUPS');TV.forEach(function(id){var o=byId[id];var r=el('div','display:flex;align-items:center;gap:10px;margin-top:6px;font-size:14px');r.appendChild(el('span','display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:15px;background:#E9EEFB;color:#24398A;font-size:10px;font-weight:700',o.ini));r.appendChild(el('span','flex:1;font-weight:700','#'+o.id));r.appendChild(el('span','color:'+(o.late?'#141B45':'#7F7770')+';font-weight:'+(o.late?700:400),o.when));n.appendChild(r)});
  n.appendChild(el('span','font-size:11.5px;color:#7F7770;margin-top:10px','Sales, best sellers and KPIs are sample numbers.'));
  g2.appendChild(a);g2.appendChild(b);g2.appendChild(n);box.appendChild(g2);
 }
 panel.appendChild(box);panel.style.display='flex';x.focus()}
panel.addEventListener('click',function(e){if(e.target===panel)closePanel()});
document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-open]');if(t&&!moved){openPanel(t.getAttribute('data-open'))}});
addEventListener('keydown',function(e){if(e.key==='Escape')closePanel();var t=e.target;if((e.key==='Enter'||e.key===' ')&&t.getAttribute&&t.getAttribute('data-open')){e.preventDefault();openPanel(t.getAttribute('data-open'))}});
// the right-hand TV preview card opens the same TV panel
Array.prototype.forEach.call(document.querySelectorAll('aside span'),function(sp){if(sp.textContent==='Kitchen TV preview'){var c=sp.parentElement.parentElement;c.setAttribute('data-open','tv');c.setAttribute('role','button');c.setAttribute('tabindex','0');c.setAttribute('aria-label','Open kitchen TV stats');c.style.cursor='pointer'}});
"""
i = s.rindex("})();")
s = s[:i] + NEW + s[i:]
# dragging the scene must not start from inside a panel
s = s.replace("if(e.target.closest('button,#card'))return;", "if(e.target.closest('button,#card,#panel'))return;", 1)
must("#card,#panel" in s, "pointerdown")
open('/home/claude/work/patched3.html', 'w').write(s)
print("ok")
