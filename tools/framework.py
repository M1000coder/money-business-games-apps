# Shared shell for Wave 4 standalone apps. Each generated HTML embeds this
# shell + one app-specific Core engine. No external assets, works offline.
import json

CSS = r"""
*{box-sizing:border-box}html{scroll-behavior:smooth}
:root{--hue:220;--bg:#f4f6fb;--card:#fff;--ink:#17203a;--mut:#5a6a8a;--line:#dbe2f0;
--acc:hsl(var(--hue) 75% 45%);--acc2:hsl(calc(var(--hue) + 45) 80% 50%);--ok:#0c7a4d;--bad:#b42318;--warn:#9a6700}
body.dark{--bg:#0d1220;--card:#161e33;--ink:#e8edf9;--mut:#9fb0d0;--line:#2a3757}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
a{color:var(--acc)}:focus-visible{outline:3px solid var(--acc2);outline-offset:2px;border-radius:6px}
.skip{position:absolute;left:-9999px}.skip:focus{left:1rem;top:1rem;background:var(--card);padding:.5rem 1rem;z-index:9}
header{background:linear-gradient(120deg,hsl(var(--hue) 75% 42%),hsl(calc(var(--hue) + 45) 80% 48%));color:#fff;padding:1.4rem 1rem}
.wrap{max-width:1060px;margin:auto;padding:0 1rem}
header .wrap{display:flex;gap:1rem;align-items:center;flex-wrap:wrap}
.logo{font-size:2.4rem;background:#ffffff2b;border-radius:16px;padding:.35rem .7rem;line-height:1}
h1{margin:0;font-size:1.7rem}header p{margin:.15rem 0 0;opacity:.94}
.badge{background:#ffffff30;border:1px solid #ffffff66;border-radius:99px;padding:.1rem .6rem;font-size:.8rem}
.toolbar{display:flex;gap:.5rem;flex-wrap:wrap;margin:1rem 0}
button,.btn{background:var(--acc);color:#fff;border:0;border-radius:10px;padding:.55rem 1rem;font:inherit;cursor:pointer}
button.ghost{background:var(--card);color:var(--ink);border:1px solid var(--line)}
button:hover{filter:brightness(1.1)}
.grid{display:grid;grid-template-columns:1fr 1.15fr;gap:1rem;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1.1rem;margin-bottom:1rem;box-shadow:0 2px 10px #0001}
.card h2{margin:.1rem 0 .8rem;font-size:1.15rem}
label{display:block;font-weight:600;margin:.7rem 0 .25rem}
input,select,textarea{width:100%;padding:.55rem .7rem;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);font:inherit}
textarea{min-height:110px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9rem}
.hint{color:var(--mut);font-size:.87rem}
.headline{font-size:1.45rem;font-weight:800;color:var(--acc)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:.6rem;margin:.8rem 0}
.kpi{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:.6rem}
.kpi b{display:block;font-size:1.15rem}.kpi span{color:var(--mut);font-size:.82rem}
table{width:100%;border-collapse:collapse;font-size:.93rem}
th,td{border-bottom:1px solid var(--line);padding:.42rem .5rem;text-align:left;vertical-align:top}
th{color:var(--mut);font-size:.82rem;text-transform:uppercase;letter-spacing:.03em}
.scroll{overflow:auto;max-height:460px}
.bar{display:grid;grid-template-columns:130px 1fr 90px;gap:.6rem;align-items:center;margin:.3rem 0;font-size:.9rem}
.bar i{display:block;height:14px;border-radius:99px;background:linear-gradient(90deg,var(--acc),var(--acc2));min-width:2px}
.item{border:1px solid var(--line);border-radius:12px;padding:.7rem;margin:.6rem 0;background:var(--bg)}
.item .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:.5rem}
.item label{margin:.2rem 0;font-size:.85rem}
.note{background:hsl(var(--hue) 80% 95%);border-left:4px solid var(--acc);padding:.6rem .8rem;border-radius:8px;margin:.5rem 0}
body.dark .note{background:#1c2745}
.ok{color:var(--ok)}.bad{color:var(--bad)}.warn{color:var(--warn)}
.board{display:grid;gap:4px;justify-content:center;margin:.8rem auto}
.cell{aspect-ratio:1;display:flex;align-items:center;justify-content:center;border:1px solid var(--line);
border-radius:8px;background:var(--bg);font-weight:700;cursor:pointer;min-width:34px;padding:0;color:var(--ink)}
.cell.sel{outline:3px solid var(--acc)}.cell.given{background:hsl(var(--hue) 70% 90%);cursor:default}
body.dark .cell.given{background:#24335c}
footer{color:var(--mut);font-size:.88rem;padding:1.5rem 1rem 2.5rem}
.toast{position:fixed;bottom:1rem;left:50%;transform:translateX(-50%);background:var(--ink);color:var(--bg);
padding:.6rem 1.1rem;border-radius:99px;opacity:0;pointer-events:none;transition:opacity .25s;z-index:20}
.toast.show{opacity:1}
@media(max-width:820px){.grid{grid-template-columns:1fr}h1{font-size:1.35rem}.bar{grid-template-columns:90px 1fr 70px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
@media print{.toolbar,header .badge{display:none}body{background:#fff}}
"""

HELPERS = r"""
const H={
 n:v=>{const x=parseFloat(v);return isFinite(x)?x:0},
 r2:v=>Math.round(v*100)/100,
 money:(v,c)=>{try{return new Intl.NumberFormat(undefined,{style:"currency",currency:c||"EUR"}).format(v)}catch(e){return H.r2(v)+" "+(c||"EUR")}},
 num:v=>new Intl.NumberFormat(undefined,{maximumFractionDigits:2}).format(v),
 pct:(v,d)=> (v*100).toFixed(d==null?1:d)+" %",
 clamp:(v,a,b)=>Math.min(b,Math.max(a,v)),
 sum:a=>a.reduce((s,x)=>s+H.n(x),0),
 esc:s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])),
 days:(a,b)=>Math.round((new Date(b)-new Date(a))/864e5),
 today:()=>new Date().toISOString().slice(0,10),
 addMonths:(d,m)=>{const x=new Date(d);x.setMonth(x.getMonth()+m);return x.toISOString().slice(0,10)},
 uid:()=>Math.random().toString(36).slice(2,9)
};
"""

SHELL = r"""
const KEY="__KEY__", FIELDS=__FIELDS__, ITEMS=__ITEMS__;
let state=load();
function load(){try{const s=JSON.parse(localStorage.getItem(KEY));if(s&&typeof s==="object")return Object.assign(Core.sample(),s)}catch(e){}return Core.sample()}
function save(){try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}render(false)}
function toast(m){const t=document.getElementById("toast");t.textContent=m;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2600)}
function fieldHTML(f,v){
 const id="f-"+f.k;
 if(f.type==="select")return `<label for="${id}">${H.esc(f.label)}</label><select id="${id}" data-k="${f.k}">`+
   f.options.map(o=>`<option value="${H.esc(o[0])}"${String(v)===String(o[0])?" selected":""}>${H.esc(o[1])}</option>`).join("")+"</select>"+
   (f.hint?`<div class="hint">${H.esc(f.hint)}</div>`:"");
 if(f.type==="textarea")return `<label for="${id}">${H.esc(f.label)}</label><textarea id="${id}" data-k="${f.k}">${H.esc(v)}</textarea>`+
   (f.hint?`<div class="hint">${H.esc(f.hint)}</div>`:"");
 if(f.type==="checkbox")return `<label><input type="checkbox" id="${id}" data-k="${f.k}" style="width:auto"${v?" checked":""}> ${H.esc(f.label)}</label>`;
 return `<label for="${id}">${H.esc(f.label)}</label><input id="${id}" data-k="${f.k}" type="${f.type||"text"}"`+
  (f.step?` step="${f.step}"`:"")+(f.min!=null?` min="${f.min}"`:"")+(f.max!=null?` max="${f.max}"`:"")+
  ` value="${H.esc(v)}">`+(f.hint?`<div class="hint">${H.esc(f.hint)}</div>`:"");
}
function itemsHTML(){
 if(!ITEMS)return "";
 const list=state.items||[];
 let h=`<h2>${H.esc(ITEMS.title)}</h2>`;
 list.forEach((it,i)=>{
   h+=`<div class="item"><div class="row">`+ITEMS.fields.map(f=>
     `<div><label>${H.esc(f.label)}<input data-item="${i}" data-k="${f.k}" type="${f.type||"text"}"${f.step?` step="${f.step}"`:""} value="${H.esc(it[f.k])}"></label></div>`).join("")+
     `</div><button type="button" class="ghost" data-del="${i}" aria-label="Delete row ${i+1}">Delete</button></div>`;
 });
 h+=`<button type="button" id="btn-add">+ Add ${H.esc(ITEMS.singular||"row")}</button>`;
 return h;
}
function render(rebuildForm=true){
 document.body.classList.toggle("dark",!!state._dark);
 if(rebuildForm){
   document.getElementById("form").innerHTML=FIELDS.map(f=>fieldHTML(f,state[f.k])).join("");
   document.querySelectorAll("#form [data-k]").forEach(el=>el.addEventListener("input",()=>{
     state[el.dataset.k]=el.type==="checkbox"?el.checked:(el.type==="number"?H.n(el.value):el.value);save();}));
 }
 const ib=document.getElementById("items");
 if(ITEMS){ib.innerHTML=itemsHTML();
   ib.querySelectorAll("[data-item]").forEach(el=>el.addEventListener("input",()=>{
     state.items[+el.dataset.item][el.dataset.k]=el.type==="number"?H.n(el.value):el.value;save();}));
   ib.querySelectorAll("[data-del]").forEach(b=>b.addEventListener("click",()=>{
     state.items.splice(+b.dataset.del,1);save();render(true);}));
   const add=document.getElementById("btn-add");
   if(add)add.addEventListener("click",()=>{state.items.push(Object.assign({},ITEMS.blank));save();render(true);});
 } else ib.innerHTML="";
 let r;try{r=Core.compute(state)}catch(e){r={headline:"Check your inputs",notes:[String(e.message||e)]}}
 let h="";
 if(r.headline)h+=`<div class="headline">${H.esc(r.headline)}</div>`;
 if(r.sub)h+=`<p class="hint">${H.esc(r.sub)}</p>`;
 if(r.kpis&&r.kpis.length)h+=`<div class="kpis">`+r.kpis.map(k=>`<div class="kpi"><b>${H.esc(k[1])}</b><span>${H.esc(k[0])}</span></div>`).join("")+"</div>";
 if(r.bars&&r.bars.length){const mx=Math.max(...r.bars.map(b=>Math.abs(H.n(b[1]))),1e-9);
   h+=r.bars.map(b=>`<div class="bar"><span>${H.esc(b[0])}</span><i style="width:${Math.max(1,Math.abs(H.n(b[1]))/mx*100)}%"></i><span>${H.esc(b[2]!=null?b[2]:H.num(b[1]))}</span></div>`).join("");}
 if(r.rows&&r.rows.length)h+=`<div class="scroll"><table>`+(r.cols?`<thead><tr>${r.cols.map(c=>`<th>${H.esc(c)}</th>`).join("")}</tr></thead>`:"")+
   `<tbody>${r.rows.map(row=>`<tr>${row.map(c=>`<td>${H.esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
 (r.notes||[]).forEach(nt=>h+=`<div class="note">${H.esc(nt)}</div>`);
 document.getElementById("results").innerHTML=h;
 const m=document.getElementById("mount");
 if(Core.mount)Core.mount(m,state,{save:()=>{save();render(true)},rerender:()=>render(true),toast});
 else m.innerHTML="";
}
function download(name,text,type){const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([text],{type:type||"application/json"}));a.download=name;a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
function init(){
 document.getElementById("btn-export").addEventListener("click",()=>{download(KEY+".json",JSON.stringify(state,null,2));toast("Exported JSON")});
 document.getElementById("btn-csv").addEventListener("click",()=>{
   const r=Core.compute(state);const rows=[r.cols||[]].concat(r.rows||[]);
   download(KEY+".csv",rows.map(row=>row.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(",")).join("\n"),"text/csv");toast("Exported CSV")});
 const fi=document.getElementById("file-import");
 document.getElementById("btn-import").addEventListener("click",()=>fi.click());
 fi.addEventListener("change",()=>{const f=fi.files[0];if(!f)return;f.text().then(t=>{
   try{const s=JSON.parse(t);if(!s||typeof s!=="object")throw 0;state=Object.assign(Core.sample(),s);save();render(true);toast("Imported")}
   catch(e){toast("Invalid JSON file")}});fi.value="";});
 document.getElementById("btn-sample").addEventListener("click",()=>{state=Core.sample();save();render(true);toast("Sample data loaded")});
 document.getElementById("btn-reset").addEventListener("click",()=>{if(confirm("Reset all data in this app?")){state=Core.sample();save();render(true)}});
 document.getElementById("btn-theme").addEventListener("click",()=>{state._dark=!state._dark;save()});
 document.getElementById("btn-print").addEventListener("click",()=>window.print());
 render(true);
}
if(typeof document!=="undefined")document.addEventListener("DOMContentLoaded",init);
if(typeof module!=="undefined")module.exports=Core;
"""

def render_app(app):
    fields = json.dumps(app.get("fields", []), ensure_ascii=False)
    items = json.dumps(app.get("items"), ensure_ascii=False)
    shell = SHELL.replace("__KEY__", app["storage_key"]).replace("__FIELDS__", fields).replace("__ITEMS__", items)
    api_note = ""
    if app.get("optional_api"):
        api_note = f'<p class="note"><strong>Optional free API:</strong> {app["optional_api"]} It only runs when you press its button; manual/offline mode always works as fallback. No account, no key, nothing is sent except that lookup.</p>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{app['title']} — free offline app</title>
<meta name="description" content="{app['tagline']}">
<style>:root{{--hue:{app['hue']}}}{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header><div class="wrap">
<div class="logo" aria-hidden="true">{app['icon']}</div>
<div><h1>{app['title']}</h1><p>{app['tagline']}</p>
<span class="badge">{app['family']}</span> <span class="badge">Free · MIT · offline · no account</span></div>
</div></header>
<main id="main" class="wrap">
<div class="toolbar" role="toolbar" aria-label="App actions">
<button type="button" id="btn-export">Export JSON</button>
<button type="button" id="btn-csv" class="ghost">Export CSV</button>
<button type="button" id="btn-import" class="ghost">Import JSON</button>
<input type="file" id="file-import" accept="application/json,.json" hidden aria-label="Import JSON file">
<button type="button" id="btn-sample" class="ghost">Sample data</button>
<button type="button" id="btn-print" class="ghost">Print</button>
<button type="button" id="btn-theme" class="ghost">Dark / light</button>
<button type="button" id="btn-reset" class="ghost">Reset</button>
</div>
<div class="grid">
<section class="card" aria-label="Inputs"><h2>Your inputs</h2>
<p>{app['about']}</p>{api_note}
<form id="form" onsubmit="return false"></form>
<div id="items"></div>
</section>
<section class="card" aria-label="Results"><h2>Results</h2>
<div id="mount"></div>
<div id="results" aria-live="polite"></div>
</section>
</div>
</main>
<footer class="wrap"><p>{app['disclaimer']}</p>
<p>Data stays in this browser (localStorage) unless you export it. Works fully offline after opening the file. MIT licence — free to use, copy and adapt.</p></footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>
{HELPERS}
{app['core']}
{shell}
</script>
</body>
</html>
"""
