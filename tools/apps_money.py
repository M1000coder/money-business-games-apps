# Wave 4 — money & shopping (12). Educational estimates, no real money moves.
FIN = "Educational estimate only, based on the hypotheses you enter. Not financial, tax or legal advice; verify with official sources or a qualified professional before deciding."
APPS = [
dict(slug="loan-amortization-lab", title="Loan Amortization Lab", icon="🏦", hue=215,
 family="Money & shopping", tagline="See the true total cost of a loan, month by month, before you sign.",
 about="Enter amount, annual rate and term. The engine builds the full amortization schedule, splits interest vs principal, and simulates an early repayment.",
 disclaimer=FIN,
 fields=[dict(k="amount",label="Amount borrowed",type="number",step="100"),
  dict(k="rate",label="Annual interest rate (%)",type="number",step="0.05"),
  dict(k="months",label="Term (months)",type="number",step="1"),
  dict(k="insurance",label="Monthly insurance / fees",type="number",step="1"),
  dict(k="extra",label="Extra repayment each month",type="number",step="10")],
 core=r"""
const Core={
 sample:()=>({amount:150000,rate:3.6,months:240,insurance:45,extra:0}),
 schedule(s){const P=H.n(s.amount),r=H.n(s.rate)/1200,n=Math.max(1,Math.round(H.n(s.months))),ins=H.n(s.insurance),extra=Math.max(0,H.n(s.extra));
  const pay=r>0?P*r/(1-Math.pow(1+r,-n)):P/n;let bal=P,rows=[],totI=0,m=0;
  while(bal>0.005&&m<n+600){m++;const interest=bal*r;let principal=Math.min(bal,pay-interest+extra);
   if(principal<=0){principal=Math.min(bal,extra||1)} bal-=principal;totI+=interest;
   rows.push([m,H.money(pay+ins+ (principal+interest>pay?principal+interest-pay:0)),H.money(interest),H.money(principal),H.money(Math.max(0,bal))]);}
  return{pay,rows,totI,months:m,total:P+totI+ins*m};},
 compute(s){const a=this.schedule(s),base=this.schedule({...s,extra:0});
  return{headline:H.money(a.pay+H.n(s.insurance))+" / month",
   sub:"Total cost of credit: "+H.money(a.totI+H.n(s.insurance)*a.months)+" over "+a.months+" months.",
   kpis:[["Monthly payment",H.money(a.pay+H.n(s.insurance))],["Total interest",H.money(a.totI)],
    ["Total repaid",H.money(a.total)],["Months saved by extra",String(base.months-a.months)],
    ["Interest saved",H.money(base.totI-a.totI)]],
   cols:["Month","Paid","Interest","Principal","Balance"],rows:a.rows.slice(0,360),
   bars:[["Principal",H.n(s.amount),H.money(H.n(s.amount))],["Interest",a.totI,H.money(a.totI)],["Insurance/fees",H.n(s.insurance)*a.months,H.money(H.n(s.insurance)*a.months)]],
   notes:["Fixed-rate, monthly payments assumed. Early-repayment penalties and rate changes are not modelled — ask the lender for the official amortization table and APR (TAEG)."]};},
 test(){const a=this.schedule({amount:12000,rate:0,months:12,insurance:0,extra:0});
  const b=this.schedule({amount:100000,rate:3.6,months:240,insurance:0,extra:200});
  const c=this.schedule({amount:100000,rate:3.6,months:240,insurance:0,extra:0});
  return a.pay===1000&&a.totI===0&&b.months<c.months&&b.totI<c.totI&&Math.abs(c.pay-585.57)<1;}
};
"""),
dict(slug="salary-net-lab", title="Salary Net Lab", icon="🧾", hue=160,
 family="Money & shopping", tagline="Convert gross to net with every assumption shown — no black box.",
 about="Adjust the employee contribution rate, part-time ratio and annual bonus to match your payslip. Everything is a visible, editable hypothesis.",
 disclaimer=FIN+" Contribution rates vary by status, contract and year; compare with a real payslip.",
 fields=[dict(k="gross",label="Gross monthly salary (full-time)",type="number",step="50"),
  dict(k="rate",label="Employee contributions (%)",type="number",step="0.5",hint="Typical private-sector range is roughly 20–25%; check your payslip."),
  dict(k="part",label="Working time (%)",type="number",step="5"),
  dict(k="bonus",label="Annual bonus (gross)",type="number",step="100"),
  dict(k="tax",label="Withholding tax rate (%)",type="number",step="0.5")],
 core=r"""
const Core={
 sample:()=>({gross:2800,rate:22,part:100,bonus:1500,tax:6}),
 calc(s){const g=H.n(s.gross)*H.clamp(H.n(s.part),0,100)/100;
  const net=g*(1-H.n(s.rate)/100),afterTax=net*(1-H.n(s.tax)/100);
  const bonusNet=H.n(s.bonus)*(1-H.n(s.rate)/100)*(1-H.n(s.tax)/100);
  return{g,net,afterTax,bonusNet,annual:afterTax*12+bonusNet,employer:g*1.42};},
 compute(s){const c=this.calc(s);
  return{headline:H.money(c.afterTax)+" net / month after withholding",
   sub:"From "+H.money(c.g)+" gross at "+s.part+"% working time.",
   kpis:[["Net before tax",H.money(c.net)],["Net after withholding",H.money(c.afterTax)],
    ["Annual net (incl. bonus)",H.money(c.annual)],["Bonus net",H.money(c.bonusNet)],
    ["Approx. employer cost*",H.money(c.employer)]],
   cols:["Step","Monthly"],rows:[["Gross",H.money(c.g)],["− Employee contributions ("+s.rate+"%)",H.money(c.g-c.net)],
    ["= Net before income tax",H.money(c.net)],["− Withholding ("+s.tax+"%)",H.money(c.net-c.afterTax)],["= Paid to you",H.money(c.afterTax)]],
   bars:[["You keep",c.afterTax,H.money(c.afterTax)],["Contributions",c.g-c.net,H.money(c.g-c.net)],["Withholding",c.net-c.afterTax,H.money(c.net-c.afterTax)]],
   notes:["*Employer cost uses a rough ×1.42 illustration, not an official rate. Overtime, benefits in kind, meal vouchers and specific statuses are not modelled."]};},
 test(){const c=this.calc({gross:3000,rate:20,part:100,bonus:0,tax:0});
  const p=this.calc({gross:3000,rate:20,part:50,bonus:0,tax:10});
  return c.net===2400&&Math.abs(p.afterTax-1080)<0.01;}
};
"""),
dict(slug="tax-brackets-lab", title="Tax Brackets Lab", icon="📊", hue=255,
 family="Money & shopping", tagline="Understand progressive tax brackets with your own editable scale.",
 about="Edit the bracket thresholds and rates (one per line: threshold rate%). The engine applies each rate only to the slice inside its bracket — the most common misunderstanding, made visible.",
 disclaimer=FIN+" The default scale is illustrative; enter the current official scale for your country/year.",
 fields=[dict(k="income",label="Taxable income (annual)",type="number",step="500"),
  dict(k="parts",label="Household parts / quotient",type="number",step="0.5"),
  dict(k="brackets",label="Brackets: threshold rate% (one per line)",type="textarea")],
 core=r"""
const Core={
 sample:()=>({income:42000,parts:2,brackets:"0 0\n11294 11\n28797 30\n82341 41\n177106 45"}),
 parse(t){return String(t).split(/\n+/).map(l=>l.trim().split(/[\s;]+/).map(Number))
   .filter(a=>a.length>=2&&isFinite(a[0])&&isFinite(a[1])).sort((a,b)=>a[0]-b[0]);},
 tax(income,parts,brackets){const q=income/Math.max(0.5,parts);let tax=0,rows=[];
  brackets.forEach((b,i)=>{const next=i+1<brackets.length?brackets[i+1][0]:Infinity;
   const slice=Math.max(0,Math.min(q,next)-b[0]);const t=slice*b[1]/100;tax+=t;
   rows.push([H.money(b[0])+" → "+(next===Infinity?"∞":H.money(next)),b[1]+" %",H.money(slice*parts),H.money(t*parts)]);});
  return{tax:tax*parts,rows,marginal:(brackets.filter(b=>q>b[0]).pop()||[0,0])[1]};},
 compute(s){const br=this.parse(s.brackets),r=this.tax(H.n(s.income),H.n(s.parts)||1,br);
  const eff=H.n(s.income)>0?r.tax/H.n(s.income):0;
  return{headline:H.money(r.tax)+" estimated tax",
   sub:"Effective rate "+H.pct(eff)+" — marginal rate "+r.marginal+" % (only the top slice pays it).",
   kpis:[["Estimated tax",H.money(r.tax)],["Effective rate",H.pct(eff)],["Marginal rate",r.marginal+" %"],
    ["Net after tax",H.money(H.n(s.income)-r.tax)],["Monthly equivalent",H.money(r.tax/12)]],
   cols:["Bracket (per part)","Rate","Income in slice","Tax"],rows:r.rows,
   notes:["Deductions, credits, caps on the family quotient and special regimes are not modelled. Always check the official simulator of your tax authority."]};},
 test(){const br=this.parse("0 0\n10000 10\n30000 30");
  const r=this.tax(40000,1,br); // 0 + 20000*10% + 10000*30% = 5000
  const r2=this.tax(40000,2,br); // per part 20000 -> 1000/part -> 2000
  return Math.abs(r.tax-5000)<0.01&&Math.abs(r2.tax-2000)<0.01&&r.marginal===30;}
};
"""),
dict(slug="currency-fee-lab", title="Currency Fee Lab", icon="💱", hue=190,
 family="Money & shopping", tagline="Convert currencies and expose the hidden margin in any quoted rate.",
 about="Type the reference rate and the rate you were quoted: the engine shows the real fee. Optionally fetch the free Frankfurter reference rate (ECB-based, daily) — manual entry always works offline.",
 disclaimer="Reference rates are indicative daily rates, not live market quotes. Compare the total you receive, not just the headline rate.",
 optional_api="Frankfurter (frankfurter.dev, MIT, no key) for daily reference rates.",
 fields=[dict(k="amount",label="Amount",type="number",step="10"),
  dict(k="from",label="From currency",type="text"),dict(k="to",label="To currency",type="text"),
  dict(k="ref",label="Reference rate (1 from = x to)",type="number",step="0.0001"),
  dict(k="quoted",label="Quoted rate you were offered",type="number",step="0.0001"),
  dict(k="fee",label="Fixed fee (in from-currency)",type="number",step="0.5"),
  dict(k="rateDate",label="Reference rate date / source",type="text")],
 core=r"""
const Core={
 sample:()=>({amount:500,from:"EUR",to:"USD",ref:1.069,quoted:1.02,fee:3.9,rateDate:"manual entry"}),
 calc(s){const a=H.n(s.amount),ref=H.n(s.ref),q=H.n(s.quoted),fee=H.n(s.fee);
  const fair=a*ref,got=(a-fee)*q,margin=ref>0?(ref-q)/ref:0;
  return{fair,got,lost:fair-got,margin,effective:a>0?got/a:0};},
 compute(s){const c=this.calc(s);
  return{headline:"You receive "+H.num(c.got)+" "+s.to,
   sub:"At the reference rate you would get "+H.num(c.fair)+" "+s.to+" — difference "+H.num(c.lost)+" "+s.to+".",
   kpis:[["Hidden margin",H.pct(c.margin,2)],["Fixed fee",H.num(H.n(s.fee))+" "+s.from],
    ["Effective rate",c.effective.toFixed(4)],["Total cost vs reference",H.num(c.lost)+" "+s.to]],
   cols:["","Rate","You get"],rows:[["Reference ("+s.rateDate+")",H.n(s.ref).toFixed(4),H.num(c.fair)+" "+s.to],
    ["Quoted to you",H.n(s.quoted).toFixed(4),H.num(c.got)+" "+s.to]],
   bars:[["At reference",c.fair,H.num(c.fair)],["Quoted",c.got,H.num(c.got)]],
   notes:["A '0 fee' offer often hides the cost in a worse rate. Compare the final amount received."]};},
 mount(el,state,api){el.innerHTML='<button type="button" id="fx-btn">Fetch reference rate (Frankfurter, free, no key)</button> <span class="hint" id="fx-msg"></span>';
  el.querySelector("#fx-btn").addEventListener("click",async()=>{
   const msg=el.querySelector("#fx-msg");msg.textContent="Fetching…";
   try{const r=await fetch("https://api.frankfurter.dev/v1/latest?base="+encodeURIComponent(state.from)+"&symbols="+encodeURIComponent(state.to));
    if(!r.ok)throw new Error(r.status);const d=await r.json();
    state.ref=d.rates[state.to];state.rateDate=d.date+" · Frankfurter/ECB";api.save();
   }catch(e){msg.textContent="Fetch failed (offline?) — manual rate kept.";}});},
 test(){const c=this.calc({amount:100,ref:1.10,quoted:1.05,fee:0});
  return Math.abs(c.fair-110)<1e-9&&Math.abs(c.lost-5)<1e-9&&Math.abs(c.margin-(0.05/1.10))<1e-9;}
};
"""),
dict(slug="unit-price-duel", title="Unit Price Duel", icon="⚖️", hue=35,
 family="Money & shopping", tagline="Which pack is really cheaper? Price per kilo, litre or unit — promos included.",
 about="Add products with price, quantity and unit. The engine normalizes to price per kg/L/unit, applies promo mechanics (e.g. buy 2 get 1 free, -30% on the second) and ranks them.",
 disclaimer="Prices are those you enter; check shelf labels — unit prices there are the legal reference in many countries.",
 fields=[dict(k="unit",label="Compare per",type="select",options=[["kg","kilogram"],["L","litre"],["unit","unit"],["100g","100 g"]])],
 items=dict(title="Products",singular="product",
  fields=[dict(k="name",label="Name"),dict(k="price",label="Price",type="number",step="0.01"),
   dict(k="qty",label="Quantity (g, ml or units)",type="number",step="1"),
   dict(k="promo",label="Promo: free extra qty",type="number",step="1")],
  blank=dict(name="New product",price=1,qty=500,promo=0)),
 core=r"""
const Core={
 sample:()=>({unit:"kg",items:[
  {name:"Pasta 500 g",price:1.19,qty:500,promo:0},
  {name:"Pasta 1 kg",price:1.99,qty:1000,promo:0},
  {name:"Pasta 500 g + 250 g free",price:1.29,qty:500,promo:250},
  {name:"Bulk pasta 5 kg",price:8.49,qty:5000,promo:0}]}),
 per(it,unit){const total=H.n(it.qty)+H.n(it.promo);if(total<=0)return Infinity;
  const factor=unit==="kg"||unit==="L"?1000:unit==="100g"?100:1;
  return H.n(it.price)/total*factor;},
 compute(s){const rows=(s.items||[]).map(it=>({it,p:this.per(it,s.unit)})).sort((a,b)=>a.p-b.p);
  const best=rows[0],worst=rows[rows.length-1];
  return{headline:best?("Best: "+best.it.name+" — "+H.money(best.p)+" / "+s.unit):"Add a product",
   sub:rows.length>1?("Choosing the best over the worst saves "+H.pct(1-best.p/worst.p)+" per "+s.unit+"."):"",
   kpis:rows.slice(0,4).map(r=>[r.it.name,H.money(r.p)+" / "+s.unit]),
   cols:["Rank","Product","Shelf price","Total qty","Price / "+s.unit,"vs best"],
   rows:rows.map((r,i)=>[i+1,r.it.name,H.money(H.n(r.it.price)),H.num(H.n(r.it.qty)+H.n(r.it.promo)),H.money(r.p),i===0?"—":"+"+H.pct(r.p/best.p-1)]),
   bars:rows.map(r=>[r.it.name,r.p,H.money(r.p)]),
   notes:["Free extra quantity is included in the unit price. Watch expiry dates and storage: the cheapest per kilo is not a saving if it is wasted."]};},
 test(){const a=this.per({price:2,qty:500,promo:0},"kg"),b=this.per({price:2,qty:500,promo:500},"kg");
  return a===4&&b===2;}
};
"""),
dict(slug="fake-discount-detector", title="Fake Discount Detector", icon="🏷️", hue=0,
 family="Money & shopping", tagline="Is that -50% real? Compare against your own dated price history.",
 about="Record prices you actually saw, with dates. The engine computes the real discount versus the lowest and median observed price, and flags inflated 'before' prices.",
 disclaimer="Verdict is based only on prices you recorded. In the EU, the reference price rules (Omnibus directive) generally use the lowest price of the previous 30 days.",
 fields=[dict(k="product",label="Product",type="text"),
  dict(k="claimed",label="Claimed 'before' price",type="number",step="0.01"),
  dict(k="now",label="Price now",type="number",step="0.01")],
 items=dict(title="Prices you observed",singular="observation",
  fields=[dict(k="date",label="Date",type="date"),dict(k="price",label="Price seen",type="number",step="0.01"),
   dict(k="where",label="Where")],
  blank=dict(date="2026-12-01",price=99,where="shop")),
 core=r"""
const Core={
 sample:()=>({product:"Headphones X200",claimed:199,now:119,items:[
  {date:"2026-10-05",price:129,where:"Store A"},{date:"2026-11-02",price:124,where:"Store B"},
  {date:"2026-11-20",price:135,where:"Store A"},{date:"2026-12-01",price:119,where:"Store C"}]}),
 analyze(s){const prices=(s.items||[]).map(i=>H.n(i.price)).filter(p=>p>0).sort((a,b)=>a-b);
  const now=H.n(s.now),claimed=H.n(s.claimed);
  const low=prices.length?prices[0]:null;
  const med=prices.length?prices[Math.floor(prices.length/2)]:null;
  return{low,med,claimedDisc:claimed>0?1-now/claimed:0,
   realDisc:low?1-now/low:null,medDisc:med?1-now/med:null,
   inflated:low?claimed/low-1:null};},
 compute(s){const a=this.analyze(s);
  const verdict=a.realDisc==null?"No history yet — record prices before trusting a discount.":
   a.realDisc>0.02?"Real discount vs your lowest observed price.":
   a.realDisc>=-0.02?"Not a discount: this matches your lowest observed price.":
   "More expensive than a price you already saw — the 'discount' is misleading.";
  return{headline:verdict,
   sub:s.product+": claimed -"+H.pct(a.claimedDisc,0)+", real vs lowest observed: "+(a.realDisc==null?"—":H.pct(a.realDisc,0))+".",
   kpis:[["Claimed discount",H.pct(a.claimedDisc)],["Vs lowest observed",a.realDisc==null?"—":H.pct(a.realDisc)],
    ["Vs median observed",a.medDisc==null?"—":H.pct(a.medDisc)],
    ["'Before' price inflation",a.inflated==null?"—":H.pct(a.inflated)]],
   cols:["Date","Price","Where"],rows:(s.items||[]).map(i=>[i.date,H.money(H.n(i.price)),i.where]),
   bars:[["Claimed before",H.n(s.claimed),H.money(H.n(s.claimed))],["Lowest observed",a.low||0,a.low?H.money(a.low):"—"],["Now",H.n(s.now),H.money(H.n(s.now))]],
   notes:["Countdown timers and 'only 2 left' are pressure tactics, not proof of a deal. Your dated history is."]};},
 test(){const a=this.analyze({claimed:200,now:120,items:[{price:130},{price:125},{price:140}]});
  return a.low===125&&Math.abs(a.claimedDisc-0.4)<1e-9&&Math.abs(a.realDisc-(1-120/125))<1e-9;}
};
"""),
dict(slug="resale-value-lab", title="Resale Value Lab", icon="♻️", hue=130,
 family="Money & shopping", tagline="Price a used item fairly: depreciation, condition and a floor/ceiling range.",
 about="Pick a category depreciation curve, age and condition. Get a suggested asking price, a quick-sale floor and a patient ceiling — then adjust with local listings you check yourself.",
 disclaimer="Indicative range only; real value depends on demand, brand, completeness and season. No marketplace is contacted.",
 fields=[dict(k="item",label="Item",type="text"),dict(k="newPrice",label="Price when new",type="number",step="1"),
  dict(k="age",label="Age (years)",type="number",step="0.5"),
  dict(k="category",label="Category",type="select",options=[["electronics","Electronics (fast)"],["appliance","Appliance"],["furniture","Furniture"],["bike","Bike"],["clothing","Clothing"],["tool","Tools (slow)"]]),
  dict(k="condition",label="Condition",type="select",options=[["mint","Like new"],["good","Good"],["worn","Worn"],["faulty","Faulty / for parts"]]),
  dict(k="box",label="Original box + accessories",type="checkbox")],
 core=r"""
const Core={
 sample:()=>({item:"City bike",newPrice:650,age:3,category:"bike",condition:"good",box:false}),
 rates:{electronics:0.45,appliance:0.30,furniture:0.25,bike:0.22,clothing:0.50,tool:0.15},
 cond:{mint:1,good:0.8,worn:0.55,faulty:0.25},
 value(s){const r=this.rates[s.category]||0.3;
  let v=H.n(s.newPrice)*Math.pow(1-r,H.n(s.age))*(this.cond[s.condition]||0.8);
  if(s.box)v*=1.08;return v;},
 compute(s){const v=this.value(s);
  const rows=[0,1,2,3,5,8].map(y=>[y+" yr",H.money(this.value({...s,age:y}))]);
  return{headline:"Suggested asking price: "+H.money(Math.round(v)),
   sub:s.item+" — quick-sale floor "+H.money(Math.round(v*0.8))+", patient ceiling "+H.money(Math.round(v*1.2))+".",
   kpis:[["Asking price",H.money(Math.round(v))],["Quick sale (−20%)",H.money(Math.round(v*0.8))],
    ["Patient (+20%)",H.money(Math.round(v*1.2))],["Kept vs new",H.pct(H.n(s.newPrice)?v/H.n(s.newPrice):0)]],
   cols:["If age were","Value"],rows,
   bars:rows.map(r=>[r[0],parseFloat(String(r[1]).replace(/[^0-9.]/g,"")),r[1]]),
   notes:["Good photos, honest defects list and proof of purchase raise the real price more than any formula. Never ship before payment is secured through a protected route."]};},
 test(){const v=this.value({newPrice:1000,age:1,category:"electronics",condition:"mint",box:false});
  const w=this.value({newPrice:1000,age:1,category:"tool",condition:"mint",box:false});
  return Math.abs(v-550)<0.01&&w>v;}
};
"""),
dict(slug="warranty-vault", title="Warranty Vault", icon="🛡️", hue=275,
 family="Money & shopping", tagline="Never discover a warranty expired yesterday. Register, alert, export proof.",
 about="Register purchases with warranty end dates. The engine sorts by urgency, flags expired/expiring items and keeps seller, serial and receipt notes together.",
 disclaimer="Legal guarantee durations vary by country and product; enter the end date from your documents. This register is not a proof of purchase by itself — keep receipts.",
 fields=[dict(k="warnDays",label="Warn me this many days before expiry",type="number",step="1")],
 items=dict(title="Purchases under warranty",singular="purchase",
  fields=[dict(k="name",label="Product"),dict(k="bought",label="Bought on",type="date"),
   dict(k="ends",label="Warranty ends",type="date"),dict(k="seller",label="Seller"),
   dict(k="serial",label="Serial / order no.")],
  blank=dict(name="New purchase",bought="2026-12-01",ends="2028-12-01",seller="",serial="")),
 core=r"""
const Core={
 sample:()=>({warnDays:60,items:[
  {name:"Washing machine",bought:"2024-03-10",ends:"2029-03-10",seller:"ElectroShop",serial:"WM-88412"},
  {name:"Smartphone",bought:"2025-01-15",ends:"2027-01-15",seller:"PhoneStore",serial:"IMEI on box"},
  {name:"Headphones",bought:"2024-12-20",ends:"2026-12-20",seller:"AudioPlace",serial:"HP-2210"}]}),
 status(it,today,warn){const d=H.days(today,it.ends);
  return d<0?"EXPIRED":d<=warn?"EXPIRING SOON":"Covered";},
 compute(s){const today=H.today(),warn=H.n(s.warnDays)||60;
  const rows=(s.items||[]).map(it=>({...it,d:H.days(today,it.ends),st:this.status(it,today,warn)}))
   .sort((a,b)=>a.d-b.d);
  const exp=rows.filter(r=>r.st==="EXPIRED").length,soon=rows.filter(r=>r.st==="EXPIRING SOON").length;
  return{headline:soon?soon+" warranty(ies) expiring within "+warn+" days":"No warranty expiring soon",
   sub:rows.length+" registered · "+exp+" expired · next expiry: "+(rows.find(r=>r.d>=0)?.ends||"—"),
   kpis:[["Registered",String(rows.length)],["Expiring soon",String(soon)],["Expired",String(exp)]],
   cols:["Product","Ends","Days left","Status","Seller","Serial"],
   rows:rows.map(r=>[r.name,r.ends,r.d,r.st,r.seller,r.serial]),
   notes:["Before expiry: test the product, check for defects, and file any claim in writing so you keep a dated trace."]};},
 test(){return this.status({ends:"2026-01-01"},"2026-06-01",60)==="EXPIRED"&&
   this.status({ends:"2026-06-20"},"2026-06-01",60)==="EXPIRING SOON"&&
   this.status({ends:"2028-01-01"},"2026-06-01",60)==="Covered";}
};
"""),
dict(slug="home-inventory", title="Home Inventory for Insurance", icon="🏠", hue=20,
 family="Money & shopping", tagline="Room-by-room inventory with replacement values, ready before any claim.",
 about="List valuables by room with purchase and replacement values. Totals per room show whether your cover matches reality; export JSON/CSV as dated proof.",
 disclaimer="An inventory helps a claim but does not replace invoices/photos. Store an exported copy outside the home (e.g. with a trusted person or encrypted drive).",
 fields=[dict(k="cover",label="Your contents cover limit",type="number",step="1000")],
 items=dict(title="Items",singular="item",
  fields=[dict(k="name",label="Item"),dict(k="room",label="Room"),
   dict(k="bought",label="Purchase value",type="number",step="1"),
   dict(k="replace",label="Replacement value",type="number",step="1"),
   dict(k="serial",label="Serial / note")],
  blank=dict(name="New item",room="Living room",bought=100,replace=120,serial="")),
 core=r"""
const Core={
 sample:()=>({cover:30000,items:[
  {name:"Sofa",room:"Living room",bought:1200,replace:1400,serial:""},
  {name:"TV 55\"",room:"Living room",bought:700,replace:650,serial:"TV-5521"},
  {name:"Laptop",room:"Office",bought:1100,replace:1200,serial:"LT-0093"},
  {name:"Washing machine",room:"Laundry",bought:550,replace:600,serial:"WM-88412"},
  {name:"Bike",room:"Garage",bought:650,replace:700,serial:"frame no. on receipt"}]}),
 totals(s){const byRoom={};let rep=0,bought=0;
  (s.items||[]).forEach(it=>{byRoom[it.room]=(byRoom[it.room]||0)+H.n(it.replace);
   rep+=H.n(it.replace);bought+=H.n(it.bought);});
  return{byRoom,rep,bought};},
 compute(s){const t=this.totals(s),cover=H.n(s.cover);
  const gap=cover-t.rep;
  return{headline:"Replacement total: "+H.money(t.rep),
   sub:gap>=0?("Cover headroom: "+H.money(gap)+"."):("Under-insured by "+H.money(-gap)+" versus your listed items."),
   kpis:[["Items",String((s.items||[]).length)],["Purchase total",H.money(t.bought)],
    ["Replacement total",H.money(t.rep)],["Cover limit",H.money(cover)]],
   cols:["Room","Replacement value"],rows:Object.entries(t.byRoom).sort((a,b)=>b[1]-a[1]).map(([r,v])=>[r,H.money(v)]),
   bars:Object.entries(t.byRoom).map(([r,v])=>[r,v,H.money(v)]),
   notes:["Update after big purchases and re-export. High-value items may need to be declared individually — check your policy."]};},
 test(){const t=this.totals({items:[{room:"A",bought:10,replace:12},{room:"A",bought:5,replace:6},{room:"B",bought:1,replace:2}]});
  return t.rep===20&&t.byRoom.A===18;}
};
"""),
dict(slug="donation-planner", title="Donation Planner", icon="💝", hue=330,
 family="Money & shopping", tagline="Plan giving calmly: budget share, regularity, and deduction estimate.",
 about="Set a monthly giving budget as a share of income, allocate it across causes, and estimate the tax deduction with your own editable rate and cap.",
 disclaimer=FIN+" Deduction rules, eligible organisations and caps vary; keep official receipts and verify eligibility.",
 fields=[dict(k="income",label="Monthly net income",type="number",step="100"),
  dict(k="share",label="Share given (%)",type="number",step="0.5"),
  dict(k="dedRate",label="Deduction rate (%)",type="number",step="1"),
  dict(k="dedCap",label="Annual deduction cap (0 = none)",type="number",step="100")],
 items=dict(title="Causes",singular="cause",
  fields=[dict(k="name",label="Cause / organisation"),dict(k="weight",label="Share of budget (%)",type="number",step="5")],
  blank=dict(name="New cause",weight=10)),
 core=r"""
const Core={
 sample:()=>({income:2400,share:2,dedRate:66,dedCap:0,items:[
  {name:"Food bank",weight:50},{name:"Animal shelter",weight:30},{name:"Local library fund",weight:20}]}),
 calc(s){const monthly=H.n(s.income)*H.n(s.share)/100,annual=monthly*12;
  let ded=annual*H.n(s.dedRate)/100;if(H.n(s.dedCap)>0)ded=Math.min(ded,H.n(s.dedCap));
  const wsum=H.sum((s.items||[]).map(i=>i.weight))||1;
  return{monthly,annual,ded,realCost:annual-ded,
   alloc:(s.items||[]).map(i=>[i.name,H.money(monthly*H.n(i.weight)/wsum),H.money(annual*H.n(i.weight)/wsum)])};},
 compute(s){const c=this.calc(s);
  return{headline:H.money(c.monthly)+" / month to causes you chose",
   sub:"Annual "+H.money(c.annual)+" · estimated deduction "+H.money(c.ded)+" · real cost "+H.money(c.realCost)+".",
   kpis:[["Monthly giving",H.money(c.monthly)],["Annual giving",H.money(c.annual)],
    ["Est. deduction",H.money(c.ded)],["Real annual cost",H.money(c.realCost)]],
   cols:["Cause","Monthly","Annual"],rows:c.alloc,
   bars:c.alloc.map(a=>[a[0],parseFloat(String(a[1]).replace(/[^0-9.]/g,"")),a[1]]),
   notes:["Regular small donations help charities plan. Check that each organisation is eligible for deduction and publishes accounts."]};},
 test(){const c=this.calc({income:2000,share:5,dedRate:50,dedCap:0,items:[{name:"A",weight:100}]});
  return c.monthly===100&&c.annual===1200&&c.ded===600;}
};
"""),
dict(slug="retirement-scenarios", title="Retirement Scenarios", icon="🌅", hue=45,
 family="Money & shopping", tagline="Project savings under clear hypotheses — ranges, not promises.",
 about="Model monthly saving with three return scenarios and inflation. The point is sensitivity: see how age, amount and fees change the outcome. No product is sold here.",
 disclaimer=FIN+" Markets can fall; past performance does not guarantee future returns. This tool sells nothing and recommends no product.",
 fields=[dict(k="age",label="Current age",type="number",step="1"),
  dict(k="retireAge",label="Target age",type="number",step="1"),
  dict(k="start",label="Already saved",type="number",step="500"),
  dict(k="monthly",label="Monthly saving",type="number",step="25"),
  dict(k="inflation",label="Inflation (%)",type="number",step="0.1"),
  dict(k="fees",label="Annual fees (%)",type="number",step="0.1")],
 core=r"""
const Core={
 sample:()=>({age:32,retireAge:65,start:8000,monthly:250,inflation:2,fees:0.5}),
 project(s,annualReturn){const years=Math.max(0,H.n(s.retireAge)-H.n(s.age));
  const r=(annualReturn-H.n(s.fees))/100/12,n=years*12;let bal=H.n(s.start);
  for(let i=0;i<n;i++)bal=bal*(1+r)+H.n(s.monthly);
  const real=bal/Math.pow(1+H.n(s.inflation)/100,years);
  return{bal,real,years,paid:H.n(s.start)+H.n(s.monthly)*n};},
 compute(s){const sc=[["Cautious 2%",2],["Central 4%",4],["Optimistic 6%",6]].map(([n,r])=>[n,this.project(s,r)]);
  return{headline:"Central scenario: "+H.money(Math.round(sc[1][1].bal))+" at age "+s.retireAge,
   sub:"In today's money (after inflation): "+H.money(Math.round(sc[1][1].real))+". You would have paid in "+H.money(sc[1][1].paid)+".",
   kpis:sc.map(([n,p])=>[n,H.money(Math.round(p.bal))]).concat([["Paid in total",H.money(sc[1][1].paid)]]),
   cols:["Scenario","Nominal","In today's money","Paid in"],
   rows:sc.map(([n,p])=>[n,H.money(Math.round(p.bal)),H.money(Math.round(p.real)),H.money(p.paid)]),
   bars:sc.map(([n,p])=>[n,p.bal,H.money(Math.round(p.bal))]),
   notes:["Fees compound too: try 0.2% vs 1.5% to see the difference. State pension, taxes and life events are not modelled."]};},
 test(){const p=this.project({age:60,retireAge:61,start:0,monthly:100,inflation:0,fees:0},0);
  const q=this.project({age:30,retireAge:65,start:0,monthly:100,inflation:2,fees:0},4);
  return p.bal===1200&&q.bal>42000&&q.real<q.bal;}
};
"""),
dict(slug="shared-pot-ledger", title="Shared Pot Ledger", icon="🤝", hue=100,
 family="Money & shopping", tagline="A transparent register for a group pot — everyone can verify the totals.",
 about="Record contributions and expenses for a shared project (party, team kit, neighbourhood event). Balances per person are computed openly; export and share the file so anyone can audit. No real money moves through this app.",
 disclaimer="This is a register, not a payment service. Settle real payments through your usual protected channels and keep receipts.",
 fields=[dict(k="pot",label="Pot name",type="text"),dict(k="goal",label="Goal amount (0 = none)",type="number",step="10")],
 items=dict(title="Entries (+ contribution, − expense)",singular="entry",
  fields=[dict(k="who",label="Person / expense"),dict(k="amount",label="Amount (+/−)",type="number",step="1"),
   dict(k="date",label="Date",type="date"),dict(k="note",label="Note")],
  blank=dict(who="Name",amount=10,date="2026-12-01",note="")),
 core=r"""
const Core={
 sample:()=>({pot:"Neighbourhood party",goal:300,items:[
  {who:"Alex",amount:50,date:"2026-12-01",note:"contribution"},
  {who:"Sam",amount:50,date:"2026-12-02",note:"contribution"},
  {who:"Jo",amount:30,date:"2026-12-03",note:"contribution"},
  {who:"Drinks (expense)",amount:-64,date:"2026-12-10",note:"receipt kept"},
  {who:"Chairs rental (expense)",amount:-40,date:"2026-12-11",note:""}]}),
 totals(s){let inn=0,out=0;const byWho={};
  (s.items||[]).forEach(i=>{const a=H.n(i.amount);if(a>=0)inn+=a;else out+=-a;
   byWho[i.who]=(byWho[i.who]||0)+a;});
  return{inn,out,balance:inn-out,byWho};},
 compute(s){const t=this.totals(s),goal=H.n(s.goal);
  return{headline:s.pot+": balance "+H.money(t.balance),
   sub:"Collected "+H.money(t.inn)+" · spent "+H.money(t.out)+(goal?(" · goal "+H.money(goal)+" ("+H.pct(t.inn/goal,0)+" collected)"):""),
   kpis:[["Collected",H.money(t.inn)],["Spent",H.money(t.out)],["Balance",H.money(t.balance)],
    ["Entries",String((s.items||[]).length)]],
   cols:["Person / expense","Net"],rows:Object.entries(t.byWho).map(([w,v])=>[w,H.money(v)]),
   bars:[["Collected",t.inn,H.money(t.inn)],["Spent",t.out,H.money(t.out)],["Balance",t.balance,H.money(t.balance)]],
   notes:["Share the exported JSON with the group: anyone can re-import it and verify every total. Refund rules should be agreed before collecting."]};},
 test(){const t=this.totals({items:[{who:"A",amount:50},{who:"B",amount:50},{who:"X",amount:-30}]});
  return t.balance===70&&t.inn===100&&t.out===30;}
};
"""),
]
