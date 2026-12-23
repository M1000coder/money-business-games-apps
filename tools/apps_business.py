# Wave 4 — business & dev utilities (14).
BIZ = "Local planning tool: figures come from your inputs. Verify tax, legal and contractual obligations with official sources before committing."
APPS = [
dict(slug="quote-builder", title="Quote Builder", icon="📋", hue=210,
 family="Business & dev", tagline="Clear quotes with options, deposit and validity — no surprise totals.",
 about="Build line items with quantities, unit prices and VAT rates. Options are priced separately so the client sees exactly what is included. Print or export as the quote record.",
 disclaimer=BIZ+" A quote's legal mentions depend on your country and trade; add them before sending.",
 fields=[dict(k="client",label="Client",type="text"),dict(k="title",label="Job title",type="text"),
  dict(k="deposit",label="Deposit requested (%)",type="number",step="5"),
  dict(k="validity",label="Valid for (days)",type="number",step="1")],
 items=dict(title="Lines (option = 1 if optional)",singular="line",
  fields=[dict(k="label",label="Description"),dict(k="qty",label="Qty",type="number",step="0.5"),
   dict(k="price",label="Unit price excl. tax",type="number",step="1"),
   dict(k="vat",label="VAT %",type="number",step="0.5"),dict(k="option",label="Option? 0/1",type="number",step="1")],
  blank=dict(label="New line",qty=1,price=100,vat=20,option=0)),
 core=r"""
const Core={
 sample:()=>({client:"Mme Martin",title:"Bathroom refresh",deposit:30,validity:30,items:[
  {label:"Removal of old tiles (m²)",qty:12,price:35,vat:10,option:0},
  {label:"New tiling incl. materials (m²)",qty:12,price:85,vat:10,option:0},
  {label:"Painting ceiling",qty:1,price:280,vat:10,option:0},
  {label:"Option: heated towel rail",qty:1,price:340,vat:20,option:1}]}),
 totals(s){let ex=0,vat=0,optEx=0,optVat=0;
  (s.items||[]).forEach(i=>{const line=H.n(i.qty)*H.n(i.price),v=line*H.n(i.vat)/100;
   if(H.n(i.option)){optEx+=line;optVat+=v}else{ex+=line;vat+=v}});
  return{ex,vat,inc:ex+vat,optInc:optEx+optVat};},
 compute(s){const t=this.totals(s),dep=t.inc*H.n(s.deposit)/100;
  return{headline:H.money(t.inc)+" incl. tax — "+s.title,
   sub:"For "+s.client+" · deposit "+H.money(dep)+" ("+s.deposit+"%) · valid "+s.validity+" days · options +"+H.money(t.optInc)+".",
   kpis:[["Excl. tax",H.money(t.ex)],["VAT",H.money(t.vat)],["Incl. tax",H.money(t.inc)],
    ["Deposit",H.money(dep)],["Balance on completion",H.money(t.inc-dep)]],
   cols:["Line","Qty","Unit","Excl. tax","VAT %","Incl. tax"],
   rows:(s.items||[]).map(i=>[(H.n(i.option)?"OPTION — ":"")+i.label,i.qty,H.money(H.n(i.price)),
     H.money(H.n(i.qty)*H.n(i.price)),i.vat+" %",H.money(H.n(i.qty)*H.n(i.price)*(1+H.n(i.vat)/100))]),
   notes:["State what is NOT included, payment schedule and start date. Keep the signed quote with the deposit proof."]};},
 test(){const t=this.totals({items:[{qty:2,price:100,vat:20,option:0},{qty:1,price:50,vat:10,option:1}]});
  return t.inc===240&&Math.abs(t.optInc-55)<1e-9;}
};
"""),
dict(slug="margin-pricing-lab", title="Margin & Pricing Lab", icon="🎯", hue=150,
 family="Business & dev", tagline="Price from costs, not hope: margin, markup and break-even units.",
 about="Enter unit cost, fixed costs and target margin. The engine derives the selling price, distinguishes margin from markup (the classic confusion) and computes break-even volume.",
 disclaimer=BIZ,
 fields=[dict(k="cost",label="Unit cost (materials + time)",type="number",step="0.5"),
  dict(k="fixed",label="Monthly fixed costs",type="number",step="50"),
  dict(k="margin",label="Target margin on price (%)",type="number",step="1"),
  dict(k="vat",label="VAT on price (%)",type="number",step="0.5"),
  dict(k="volume",label="Expected units / month",type="number",step="1")],
 core=r"""
const Core={
 sample:()=>({cost:18,fixed:1200,margin:45,vat:20,volume:120}),
 calc(s){const cost=H.n(s.cost),m=H.clamp(H.n(s.margin),0,95)/100;
  const price=cost/(1-m),markup=cost>0?(price-cost)/cost:0;
  const unitProfit=price-cost,breakEven=unitProfit>0?Math.ceil(H.n(s.fixed)/unitProfit):Infinity;
  const profit=unitProfit*H.n(s.volume)-H.n(s.fixed);
  return{price,markup,unitProfit,breakEven,profit,incVat:price*(1+H.n(s.vat)/100)};},
 compute(s){const c=this.calc(s);
  return{headline:"Sell at "+H.money(c.price)+" excl. tax ("+H.money(c.incVat)+" incl. VAT)",
   sub:"Margin "+s.margin+"% on price = markup "+H.pct(c.markup,0)+" on cost. Break-even: "+c.breakEven+" units/month.",
   kpis:[["Price excl. tax",H.money(c.price)],["Unit profit",H.money(c.unitProfit)],
    ["Break-even units",String(c.breakEven)],["Monthly profit at volume",H.money(c.profit)]],
   cols:["Units/month","Monthly profit"],rows:[0.5,0.8,1,1.5,2].map(f=>{
     const v=Math.round(H.n(s.volume)*f);return[v,H.money(c.unitProfit*v-H.n(s.fixed))];}),
   bars:[["Unit cost",H.n(s.cost),H.money(H.n(s.cost))],["Unit profit",c.unitProfit,H.money(c.unitProfit)]],
   notes:["Margin and markup are different: 50% margin means price = 2× cost; 50% markup means price = 1.5× cost."]};},
 test(){const c=this.calc({cost:50,fixed:1000,margin:50,vat:20,volume:30});
  return c.price===100&&c.breakEven===20&&c.profit===500;}
};
"""),
dict(slug="cashflow-forecast", title="Cashflow Forecast", icon="🌊", hue=200,
 family="Business & dev", tagline="Twelve months of cash in/out, with the low point flagged before it bites.",
 about="Enter starting cash, monthly revenue, costs, growth and one-off items. The engine projects the balance and warns about the tightest month.",
 disclaimer=BIZ+" A forecast is a scenario, not a guarantee; update it with real figures monthly.",
 fields=[dict(k="start",label="Starting cash",type="number",step="500"),
  dict(k="revenue",label="Monthly revenue (month 1)",type="number",step="100"),
  dict(k="growth",label="Revenue growth (%/month)",type="number",step="0.5"),
  dict(k="costs",label="Monthly costs",type="number",step="100"),
  dict(k="oneoffMonth",label="One-off expense in month # (0=none)",type="number",step="1"),
  dict(k="oneoff",label="One-off amount",type="number",step="100")],
 core=r"""
const Core={
 sample:()=>({start:6000,revenue:4200,growth:2,costs:3600,oneoffMonth:4,oneoff:2500}),
 project(s){let bal=H.n(s.start),rev=H.n(s.revenue),rows=[],min={m:1,bal:Infinity};
  for(let m=1;m<=12;m++){const one=m===Math.round(H.n(s.oneoffMonth))?H.n(s.oneoff):0;
   const net=rev-H.n(s.costs)-one;bal+=net;
   rows.push([m,H.money(rev),H.money(H.n(s.costs)+one),H.money(net),H.money(bal)]);
   if(bal<min.bal)min={m,bal};rev*=1+H.n(s.growth)/100;}
  return{rows,min,end:bal};},
 compute(s){const p=this.project(s);
  return{headline:"Cash in 12 months: "+H.money(Math.round(p.end)),
   sub:"Tightest point: month "+p.min.m+" at "+H.money(Math.round(p.min.bal))+(p.min.bal<0?" — NEGATIVE: plan financing or cut costs before then.":"."),
   kpis:[["Starting cash",H.money(H.n(s.start))],["Lowest balance",H.money(Math.round(p.min.bal))],
    ["Month of low point",String(p.min.m)],["End balance",H.money(Math.round(p.end))]],
   cols:["Month","Revenue","Costs","Net","Balance"],rows:p.rows,
   bars:p.rows.map(r=>[ "M"+r[0],parseFloat(String(r[4]).replace(/[^0-9.-]/g,"")),r[4]]),
   notes:["Late-paying clients are the usual killer: model revenue one month later to stress-test."]};},
 test(){const p=this.project({start:1000,revenue:1000,growth:0,costs:800,oneoffMonth:0,oneoff:0});
  return p.end===3400&&p.min.bal===1200;}
};
"""),
dict(slug="team-rota-lab", title="Team Rota Lab", icon="🗓️", hue=230,
 family="Business & dev", tagline="Build a weekly rota and check hours, rest days and coverage instantly.",
 about="Assign shifts per person per day (codes: M morning, A afternoon, N night, . off). The engine totals hours, flags 7-day stretches and night-to-morning clashes.",
 disclaimer=BIZ+" Working-time law varies; this checker uses simple editable rules, not legal advice.",
 fields=[dict(k="hoursM",label="Morning shift hours",type="number",step="0.5"),
  dict(k="hoursA",label="Afternoon shift hours",type="number",step="0.5"),
  dict(k="hoursN",label="Night shift hours",type="number",step="0.5"),
  dict(k="maxHours",label="Max hours / week (alert)",type="number",step="1")],
 items=dict(title="People (7 letters: Mon–Sun, M/A/N/.)",singular="person",
  fields=[dict(k="name",label="Name"),dict(k="week",label="Week e.g. MMAA...")],
  blank=dict(name="New person",week="MMMMM..")),
 core=r"""
const Core={
 sample:()=>({hoursM:7,hoursA:7,hoursN:10,maxHours:42,items:[
  {name:"Alex",week:"MMMAA.."}, {name:"Sam",week:"..AAANN"},
  {name:"Jo",week:"MMMMM.."}, {name:"Kim",week:"NNNN..."}]}),
 analyze(s){const Hh={M:H.n(s.hoursM),A:H.n(s.hoursA),N:H.n(s.hoursN)};
  const people=(s.items||[]).map(p=>{const w=String(p.week||"").toUpperCase().padEnd(7,".").slice(0,7);
   const hours=[...w].reduce((t,c)=>t+(Hh[c]||0),0);
   const days=[...w].filter(c=>Hh[c]).length;
   const clash=/NM/.test(w);
   return{name:p.name,week:w,hours,days,clash,over:hours>H.n(s.maxHours)};});
  const cover=[0,1,2,3,4,5,6].map(d=>people.filter(p=>p.week[d]!==".").length);
  return{people,cover};},
 compute(s){const a=this.analyze(s);
  const alerts=a.people.filter(p=>p.over||p.clash||p.days===7);
  return{headline:alerts.length?alerts.length+" alert(s) to review":"Rota looks balanced",
   sub:"Coverage per day (Mon–Sun): "+a.cover.join(" · "),
   kpis:[["People",String(a.people.length)],["Total hours",H.num(H.sum(a.people.map(p=>p.hours)))],
    ["Alerts",String(alerts.length)]],
   cols:["Person","Week","Hours","Days","Flags"],
   rows:a.people.map(p=>[p.name,p.week,p.hours,p.days,
     [p.over?"over max hours":"",p.clash?"night→morning clash":"",p.days===7?"no rest day":""].filter(Boolean).join(", ")||"—"]),
   bars:a.people.map(p=>[p.name,p.hours,p.hours+" h"]),
   notes:["Share the exported file with the team so swaps start from the same version."]};},
 test(){const a=this.analyze({hoursM:7,hoursA:7,hoursN:10,maxHours:42,items:[{name:"X",week:"MMMMM.."}]});
  const b=this.analyze({hoursM:7,hoursA:7,hoursN:10,maxHours:42,items:[{name:"Y",week:"NM....."}]});
  return a.people[0].hours===35&&b.people[0].clash===true;}
};
"""),
dict(slug="pitch-builder", title="Pitch Builder", icon="🎤", hue=280,
 family="Business & dev", tagline="Problem → proof → ask: a pitch structure that forbids invented numbers.",
 about="Fill each block; every figure must carry its source. The engine checks completeness, reading time and flags unsourced claims.",
 disclaimer="Honest pitching only: figures without sources are flagged, not polished. Never present estimates as results.",
 fields=[dict(k="problem",label="Problem (who, how painful)",type="textarea"),
  dict(k="solution",label="Solution (what you built)",type="textarea"),
  dict(k="proof",label="Proof (users, tests, letters…)",type="textarea"),
  dict(k="numbers",label="Key numbers, one per line: figure — source",type="textarea"),
  dict(k="ask",label="The ask (what you need, by when)",type="textarea"),
  dict(k="minutes",label="Time limit (minutes)",type="number",step="0.5")],
 core=r"""
const Core={
 sample:()=>({problem:"Small shops lose 3 hours a week reconciling paper receipts.",
  solution:"A local-first receipt register that works offline and exports clean CSV.",
  proof:"Tested with 6 shops for 4 weeks; 5 kept using it after the trial.",
  numbers:"5 of 6 shops retained — trial log, March\n2.1 h/week saved on average — time diaries, trial",
  ask:"Looking for 20 pilot shops and feedback by June.",
  minutes:3}),
 check(s){const words=t=>String(t||"").trim().split(/\s+/).filter(Boolean).length;
  const total=words(s.problem)+words(s.solution)+words(s.proof)+words(s.ask);
  const lines=String(s.numbers||"").split(/\n+/).filter(l=>l.trim());
  const unsourced=lines.filter(l=>!/[—–-]\s*\S+/.test(l));
  const spokenMin=total/140;
  return{total,spokenMin,lines,unsourced,
   missing:["problem","solution","proof","ask"].filter(k=>words(s[k])<4)};},
 compute(s){const c=this.check(s);
  return{headline:c.missing.length?("Missing: "+c.missing.join(", ")):"Structure complete",
   sub:"≈"+c.spokenMin.toFixed(1)+" min spoken (limit "+s.minutes+") · "+c.lines.length+" figure(s), "+c.unsourced.length+" unsourced.",
   kpis:[["Words",String(c.total)],["Speaking time",c.spokenMin.toFixed(1)+" min"],
    ["Figures",String(c.lines.length)],["Unsourced figures",String(c.unsourced.length)]],
   cols:["Figure — source","Status"],rows:c.lines.map(l=>[l,c.unsourced.includes(l)?"⚠ add a source":"✓ sourced"]),
   notes:[c.spokenMin>H.n(s.minutes)?"Too long: cut words, not honesty.":"Length fits.",
    "Lead with the problem and proof; the ask must be specific and dated."]};},
 test(){const c=this.check({problem:"a b c d",solution:"a b c d",proof:"a b c d",ask:"a b c d",
   numbers:"100 users — signup log\n50% growth",minutes:3});
  return c.unsourced.length===1&&c.missing.length===0;}
};
"""),
dict(slug="competitor-watch", title="Competitor Watch (Manual)", icon="🔭", hue=240,
 family="Business & dev", tagline="Structured, dated, public-source notes — no scraping, no spying.",
 about="Record what competitors publicly show (prices, features, launches) with date and source. The engine summarises price positioning versus yours.",
 disclaimer="Manual notes from public sources only. No scraping, no fake accounts, no confidential information.",
 fields=[dict(k="myPrice",label="Your price (reference offer)",type="number",step="1")],
 items=dict(title="Observations",singular="observation",
  fields=[dict(k="name",label="Competitor"),dict(k="price",label="Public price",type="number",step="1"),
   dict(k="date",label="Seen on",type="date"),dict(k="source",label="Public source"),dict(k="note",label="Note")],
  blank=dict(name="Competitor",price=49,date="2026-12-01",source="their pricing page",note="")),
 core=r"""
const Core={
 sample:()=>({myPrice:39,items:[
  {name:"Rival A",price:49,date:"2026-12-01",source:"pricing page",note:"annual only"},
  {name:"Rival B",price:29,date:"2026-12-03",source:"pricing page",note:"no export"},
  {name:"Rival C",price:59,date:"2026-11-20",source:"press release",note:"new tier"}]}),
 stats(s){const prices=(s.items||[]).map(i=>H.n(i.price)).filter(p=>p>0).sort((a,b)=>a-b);
  if(!prices.length)return null;
  return{min:prices[0],max:prices[prices.length-1],
   med:prices[Math.floor(prices.length/2)],avg:H.sum(prices)/prices.length};},
 compute(s){const st=this.stats(s);
  return{headline:st?("Market median "+H.money(st.med)+" — you at "+H.money(H.n(s.myPrice))):"Add an observation",
   sub:st?("Range "+H.money(st.min)+"–"+H.money(st.max)+" · average "+H.money(st.avg)+"."):"",
   kpis:st?[["Cheapest",H.money(st.min)],["Median",H.money(st.med)],["Most expensive",H.money(st.max)],
    ["You vs median",H.pct(H.n(s.myPrice)/st.med-1)]]:[],
   cols:["Competitor","Price","Seen","Source","Note"],
   rows:(s.items||[]).map(i=>[i.name,H.money(H.n(i.price)),i.date,i.source,i.note]),
   bars:(s.items||[]).map(i=>[i.name,H.n(i.price),H.money(H.n(i.price))]).concat([["You",H.n(s.myPrice),H.money(H.n(s.myPrice))]]),
   notes:["Re-check monthly; stale prices mislead. Compete on value and clarity, not only price."]};},
 test(){const st=this.stats({items:[{price:10},{price:20},{price:60}]});
  return st.med===20&&st.avg===30;}
};
"""),
dict(slug="api-contract-tester", title="API Contract Tester", icon="🔌", hue=175,
 family="Business & dev", tagline="Validate JSON responses against your expected contract, locally.",
 about="Paste a sample response and a contract (field: type, one per line). The engine reports missing fields, wrong types and unexpected extras — before your users find them.",
 disclaimer="Runs entirely locally on text you paste. Never paste real secrets or personal data.",
 fields=[dict(k="contract",label="Contract (field: type — string/number/boolean/array/object)",type="textarea"),
  dict(k="payload",label="JSON response to check",type="textarea")],
 core=r"""
const Core={
 sample:()=>({contract:"id: number\nname: string\nemail: string\nroles: array\nactive: boolean",
  payload:'{\n  "id": 42,\n  "name": "Ada",\n  "roles": ["admin"],\n  "active": "yes",\n  "debug": true\n}'}),
 check(contractText,payloadText){let data;try{data=JSON.parse(payloadText)}catch(e){return{error:"Invalid JSON: "+e.message}}
  const spec={};String(contractText).split(/\n+/).forEach(l=>{const m=l.match(/^\s*([\w.]+)\s*:\s*(\w+)/);if(m)spec[m[1]]=m[2];});
  const typeOf=v=>Array.isArray(v)?"array":v===null?"null":typeof v;
  const rows=Object.entries(spec).map(([k,t])=>{
   if(!(k in data))return[k,t,"MISSING"];
   const actual=typeOf(data[k]);return[k,t,actual===t?"OK":"WRONG TYPE: got "+actual];});
  const extras=Object.keys(data).filter(k=>!(k in spec));
  return{rows,extras,ok:rows.every(r=>r[2]==="OK")};},
 compute(s){const c=this.check(s.contract,s.payload);
  if(c.error)return{headline:c.error,notes:["Fix the JSON syntax first (quotes, commas, brackets)."]};
  return{headline:c.ok?"Contract satisfied ✓":"Contract broken ✕",
   sub:c.rows.filter(r=>r[2]!=="OK").length+" problem(s), "+c.extras.length+" unexpected field(s).",
   cols:["Field","Expected","Result"],rows:c.rows.concat(c.extras.map(e=>[e,"—","UNEXPECTED (extra)"])),
   notes:["Agree contracts before building both sides; version them when they change."]};},
 test(){const c=this.check("id: number\nname: string",'{"id":"x","extra":1}');
  return c.ok===false&&c.extras.length===1&&c.rows[0][2].startsWith("WRONG")&&c.rows[1][2]==="MISSING";}
};
"""),
dict(slug="cron-expression-lab", title="Cron Expression Lab", icon="⏰", hue=260,
 family="Business & dev", tagline="Read, write and preview cron schedules in plain language.",
 about="Enter a 5-field cron expression. The engine explains it and lists the next run times, computed locally.",
 disclaimer="Preview uses your browser's local time. Servers may run in UTC — always confirm the timezone where the job runs.",
 fields=[dict(k="expr",label="Cron expression (min hour day month weekday)",type="text")],
 core=r"""
const Core={
 sample:()=>({expr:"30 8 * * 1-5"}),
 parseField(f,min,max){const out=new Set();
  f.split(",").forEach(part=>{let step=1;const sm=part.match(/^(.*)\/(\d+)$/);
   if(sm){part=sm[1];step=+sm[2];}
   let a=min,b=max;
   if(part!=="*"){const rm=part.match(/^(\d+)-(\d+)$/);
    if(rm){a=+rm[1];b=+rm[2];}else if(/^\d+$/.test(part)){a=b=+part;}else throw new Error("Bad field: "+f);}
   for(let v=a;v<=b;v+=step)if(v>=min&&v<=max)out.add(v);});
  return out;},
 parse(expr){const p=String(expr).trim().split(/\s+/);
  if(p.length!==5)throw new Error("Need exactly 5 fields");
  return{min:this.parseField(p[0],0,59),hour:this.parseField(p[1],0,23),
   dom:this.parseField(p[2],1,31),mon:this.parseField(p[3],1,12),
   dow:this.parseField(p[4],0,7)};},
 nextRuns(expr,from,count){const c=this.parse(expr);const out=[];const d=new Date(from);
  d.setSeconds(0,0);d.setMinutes(d.getMinutes()+1);
  let guard=0;
  while(out.length<count&&guard++<600000){
   const dow=d.getDay();
   if(c.min.has(d.getMinutes())&&c.hour.has(d.getHours())&&c.mon.has(d.getMonth()+1)&&
      c.dom.has(d.getDate())&&(c.dow.has(dow)||(dow===0&&c.dow.has(7))))out.push(new Date(d));
   d.setMinutes(d.getMinutes()+1);}
  return out;},
 compute(s){let runs;try{runs=this.nextRuns(s.expr,new Date(),8)}
  catch(e){return{headline:"Invalid expression",notes:[e.message,"Format: minute hour day-of-month month day-of-week. Supports *, lists, ranges and /steps."]}}
  return{headline:"Next run: "+runs[0].toLocaleString(),
   sub:"Expression: "+s.expr+" (local time)",
   cols:["#","Next runs"],rows:runs.map((r,i)=>[i+1,r.toLocaleString()]),
   notes:["Examples: '0 9 * * 1' Mondays 09:00 · '*/15 * * * *' every 15 min · '0 0 1 * *' monthly."]};},
 test(){const runs=this.nextRuns("0 9 * * 1",new Date("2026-12-21T10:00:00"),2); // 2026-12-21 is Monday
  return runs[0].getDay()===1&&runs[0].getHours()===9&&runs[0].getDate()===28;}
};
"""),
dict(slug="semver-lab", title="SemVer Lab", icon="🔖", hue=195,
 family="Business & dev", tagline="Compare versions and bump them correctly — breaking changes included.",
 about="Enter a current version and the kind of change. The engine bumps MAJOR/MINOR/PATCH, explains pre-release rules and compares two versions.",
 disclaimer="Follows Semantic Versioning 2.0.0 rules for the cases shown.",
 fields=[dict(k="current",label="Current version",type="text"),
  dict(k="change",label="Kind of change",type="select",options=[["breaking","Breaking change"],["feature","New feature (compatible)"],["fix","Bug fix only"]]),
  dict(k="other",label="Compare with version",type="text")],
 core=r"""
const Core={
 sample:()=>({current:"1.4.2",change:"feature",other:"1.4.10"}),
 parse(v){const m=String(v).trim().replace(/^v/,"").match(/^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?/);
  if(!m)throw new Error("Not a SemVer version: "+v);
  return{maj:+m[1],min:+m[2],pat:+m[3],pre:m[4]||""};},
 bump(v,change){const p=this.parse(v);
  if(change==="breaking")return (p.maj+1)+".0.0";
  if(change==="feature")return p.maj+"."+(p.min+1)+".0";
  return p.maj+"."+p.min+"."+(p.pat+1);},
 compare(a,b){const x=this.parse(a),y=this.parse(b);
  for(const k of["maj","min","pat"])if(x[k]!==y[k])return x[k]<y[k]?-1:1;
  if(x.pre===y.pre)return 0;if(!x.pre)return 1;if(!y.pre)return -1;
  return x.pre<y.pre?-1:1;},
 compute(s){let next,cmp;try{next=this.bump(s.current,s.change);cmp=this.compare(s.current,s.other)}
  catch(e){return{headline:e.message,notes:["Format: MAJOR.MINOR.PATCH, e.g. 2.0.0 or 1.0.0-beta.1"]}}
  return{headline:s.current+" → "+next,
   sub:s.current+(cmp<0?" is older than ":cmp>0?" is newer than ":" equals ")+s.other+".",
   kpis:[["Next version",next],["Change type",s.change]],
   cols:["Change","Rule","Example from "+s.current],
   rows:[["Breaking","MAJOR+1, reset rest",this.bump(s.current,"breaking")],
    ["Feature","MINOR+1, reset patch",this.bump(s.current,"feature")],
    ["Fix","PATCH+1",this.bump(s.current,"fix")]],
   notes:["Pre-releases (1.0.0-beta) sort before the release itself. 0.x versions may break on MINOR bumps — say so in your README."]};},
 test(){return this.bump("1.4.2","breaking")==="2.0.0"&&this.bump("1.4.2","fix")==="1.4.3"&&
   this.compare("1.4.2","1.4.10")<0&&this.compare("1.0.0","1.0.0-beta")>0;}
};
"""),
dict(slug="env-config-lab", title="Env Config Lab", icon="🧩", hue=165,
 family="Business & dev", tagline="Validate .env files and generate a safe .env.example — secrets redacted.",
 about="Paste .env content (use dummy values to practise). The engine checks syntax, duplicates, empty values and likely secrets, then produces a redacted example file.",
 disclaimer="Everything stays in this browser, but still: never paste production secrets into any web page. Use dummy values.",
 fields=[dict(k="env",label=".env content (dummy values!)",type="textarea")],
 core=r"""
const Core={
 sample:()=>({env:"# App config\nPORT=8080\nDATABASE_URL=postgres://localhost:5432/app\nAPI_KEY=sk-live-1234567890abcdef\nDEBUG=\nPORT=9090\nBAD LINE HERE\nEMPTY_OK=\n"}),
 analyze(text){const seen={},rows=[],example=[];
  String(text).split(/\n/).forEach((line,i)=>{const t=line.trim();
   if(!t||t.startsWith("#"))return;
   const m=t.match(/^([A-Za-z_][A-Za-z0-9_]*)=(.*)$/);
   if(!m){rows.push([i+1,t,"✕ invalid syntax"]);return;}
   const k=m[1],v=m[2];const secret=/(KEY|TOKEN|SECRET|PASSWORD|PASS|AUTH)/i.test(k)&&v.length>3;
   const issues=[];if(seen[k])issues.push("duplicate");if(v==="")issues.push("empty value");
   if(secret)issues.push("looks like a secret — redact in examples");
   seen[k]=true;rows.push([i+1,k,issues.length?"⚠ "+issues.join(", "):"✓ ok"]);
   if(!example.some(e=>e.startsWith(k+"=")))example.push(k+"="+(secret?"<redacted>":v));});
  return{rows,example:example.join("\n")};},
 compute(s){const a=this.analyze(s.env);
  const bad=a.rows.filter(r=>r[2]!=="✓ ok").length;
  return{headline:bad?bad+" issue(s) found":"Config looks clean ✓",
   sub:a.rows.length+" variable(s) checked.",
   cols:["Line","Variable","Status"],rows:a.rows,
   notes:["Safe .env.example to commit:",a.example,
    "Commit .env.example, never .env. Rotate any secret that was ever committed."]};},
 test(){const a=this.analyze("A=1\nA=2\nAPI_KEY=supersecret\nBAD LINE");
  return a.rows.length===4&&a.example.includes("API_KEY=<redacted>")&&a.rows[1][2].includes("duplicate");}
};
"""),
dict(slug="log-analyzer", title="Log Analyzer (Local)", icon="🪵", hue=30,
 family="Business & dev", tagline="Paste logs, get error counts, top messages and an hourly histogram.",
 about="Works on pasted text only — nothing is uploaded. Detects levels (ERROR/WARN/INFO…), groups repeated messages and shows when errors spike.",
 disclaimer="Scrub personal data before pasting real logs anywhere, including here.",
 fields=[dict(k="logs",label="Log lines",type="textarea")],
 core=r"""
const Core={
 sample:()=>({logs:[
  "2026-12-20T08:01:12 INFO server started",
  "2026-12-20T08:02:44 INFO GET /home 200",
  "2026-12-20T09:15:01 WARN slow query 2400ms",
  "2026-12-20T09:16:30 ERROR db connection timeout",
  "2026-12-20T09:17:02 ERROR db connection timeout",
  "2026-12-20T10:03:11 ERROR payment gateway 502",
  "2026-12-20T10:04:00 INFO GET /cart 200",
  "2026-12-20T11:40:55 WARN disk usage 82%"].join("\n")}),
 analyze(text){const lines=String(text).split(/\n+/).filter(l=>l.trim());
  const levels={},msgs={},hours={};
  lines.forEach(l=>{const lm=l.match(/\b(ERROR|WARN|WARNING|INFO|DEBUG|FATAL)\b/i);
   const level=lm?lm[1].toUpperCase().replace("WARNING","WARN"):"OTHER";
   levels[level]=(levels[level]||0)+1;
   const msg=l.replace(/^\S+\s+/,"").replace(/^(ERROR|WARN|WARNING|INFO|DEBUG|FATAL)\s*/i,"").replace(/\d+/g,"#").trim();
   msgs[msg]=(msgs[msg]||0)+1;
   const hm=l.match(/T(\d{2}):| (\d{2}):\d{2}/);const h=hm?(hm[1]||hm[2]):null;
   if(h)hours[h]=(hours[h]||0)+1;});
  return{total:lines.length,levels,
   top:Object.entries(msgs).sort((a,b)=>b[1]-a[1]).slice(0,8),
   hours:Object.entries(hours).sort()};},
 compute(s){const a=this.analyze(s.logs);
  return{headline:a.total+" lines · "+(a.levels.ERROR||0)+" errors · "+(a.levels.WARN||0)+" warnings",
   kpis:Object.entries(a.levels).map(([k,v])=>[k,String(v)]),
   cols:["Repeated message (numbers normalised)","Count"],rows:a.top,
   bars:a.hours.map(([h,v])=>[h+":00",v,String(v)]),
   notes:["Numbers are normalised to # so repeated errors group together. Fix the top repeated error first."]};},
 test(){const a=this.analyze("2026-01-01T10:00:00 ERROR boom 1\n2026-01-01T10:01:00 ERROR boom 2\n2026-01-01T11:00:00 INFO ok");
  return a.levels.ERROR===2&&a.top[0][1]===2;}
};
"""),
dict(slug="csv-forge", title="CSV Forge", icon="🧮", hue=120,
 family="Business & dev", tagline="Clean messy CSV: trim, dedupe, fix delimiters, profile columns.",
 about="Paste CSV (comma or semicolon). The engine detects the delimiter, removes duplicate/empty rows, trims cells and profiles each column (numeric? empty count?).",
 disclaimer="Local only. Check the cleaned output before replacing your original file.",
 fields=[dict(k="csv",label="CSV content",type="textarea"),
  dict(k="dedupe",label="Remove duplicate rows",type="checkbox")],
 core=r"""
const Core={
 sample:()=>({dedupe:true,csv:"name; city ;score\nAda; Paris ;12\nBob;Lyon;9\nAda; Paris ;12\n; ;\nCleo;Nantes;\nDan;Lille;15"}),
 parse(text){const lines=String(text).split(/\n/).filter(l=>l.trim()!=="");
  if(!lines.length)return{delim:",",rows:[]};
  const delim=(lines[0].split(";").length>lines[0].split(",").length)?";":",";
  const rows=lines.map(l=>l.split(delim).map(c=>c.trim().replace(/^"|"$/g,"")));
  return{delim,rows};},
 clean(s){const{delim,rows}=this.parse(s.csv);if(!rows.length)return{delim,rows:[],removed:0,profile:[]};
  const head=rows[0];let body=rows.slice(1).filter(r=>r.some(c=>c!==""));
  const before=body.length;
  if(s.dedupe){const seen=new Set();body=body.filter(r=>{const k=r.join("\u0001");
   if(seen.has(k))return false;seen.add(k);return true;});}
  const profile=head.map((h,i)=>{const vals=body.map(r=>r[i]||"");
   const empty=vals.filter(v=>v==="").length;
   const numeric=vals.filter(v=>v!==""&&isFinite(Number(v.replace(",",".")))).length;
   return[h,vals.length-empty,empty,numeric===vals.length-empty&&numeric>0?"numeric":"text"];});
  return{delim,head,body,removed:before-body.length,profile,
   out:[head].concat(body).map(r=>r.join(",")).join("\n")};},
 compute(s){const c=this.clean(s);
  return{headline:c.body.length+" clean row(s), "+c.removed+" removed",
   sub:"Delimiter detected: '"+c.delim+"' · columns: "+(c.head||[]).join(", "),
   cols:["Column","Filled","Empty","Type"],rows:c.profile,
   notes:["Cleaned CSV (copy from here or export):",c.out]};},
 test(){const c=this.clean({dedupe:true,csv:"a;b\n1;2\n1;2\n3;"});
  return c.delim===";"&&c.body.length===2&&c.removed===1&&c.profile[0][3]==="numeric";}
};
"""),
dict(slug="password-strength-lab", title="Password Strength Lab", icon="🔐", hue=350,
 family="Business & dev", tagline="Estimate password entropy locally — the password never leaves this page.",
 about="Type a test password (ideally a dummy). The engine estimates entropy from character classes and length, penalises common patterns, and suggests a passphrase approach.",
 disclaimer="Estimates only; real attackers use leaked-password lists. Use a password manager and unique passwords everywhere. Nothing typed here is stored or sent.",
 fields=[dict(k="pwd",label="Test password (use a dummy)",type="text")],
 core=r"""
const Core={
 sample:()=>({pwd:"correct-horse-battery-staple-42"}),
 analyze(p){p=String(p||"");let pool=0;
  if(/[a-z]/.test(p))pool+=26;if(/[A-Z]/.test(p))pool+=26;
  if(/\d/.test(p))pool+=10;if(/[^A-Za-z0-9]/.test(p))pool+=33;
  let bits=p.length&&pool?p.length*Math.log2(pool):0;
  const penalties=[];
  if(/(.)\1{2,}/.test(p)){bits*=0.8;penalties.push("repeated characters");}
  if(/1234|abcd|qwerty|password|azerty/i.test(p)){bits*=0.5;penalties.push("common sequence/word");}
  if(/^(19|20)\d\d/.test(p)||/(19|20)\d\d$/.test(p)){bits-=8;penalties.push("contains a year");}
  const label=bits<40?"Weak":bits<60?"Fair":bits<80?"Strong":"Excellent";
  return{bits:Math.max(0,Math.round(bits)),label,penalties,length:p.length,pool};},
 compute(s){const a=this.analyze(s.pwd);
  return{headline:a.label+" — ≈"+a.bits+" bits of entropy",
   sub:"Length "+a.length+" · character pool "+a.pool+(a.penalties.length?(" · penalties: "+a.penalties.join(", ")):""),
   kpis:[["Entropy",a.bits+" bits"],["Length",String(a.length)],["Rating",a.label]],
   bars:[["Entropy",a.bits,a.bits+" bits"],["Strong threshold",80,"80 bits"]],
   notes:["Length beats complexity: 4–5 random words make a strong, memorable passphrase.",
    "Unique password per site + a password manager + two-factor authentication."]};},
 test(){const weak=this.analyze("password123"),strong=this.analyze("correct-horse-battery-staple-42");
  return weak.label==="Weak"&&strong.bits>80;}
};
"""),
]
