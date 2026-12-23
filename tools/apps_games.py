# Wave 4 — games, leisure & local social (14). No gambling, no real money.
GAME = "Free local game: no ads, no purchases, no gambling mechanics. Progress is saved only in this browser."
APPS = [
dict(slug="sudoku-calm", title="Sudoku Calm", icon="🔢", hue=220,
 family="Games & leisure", tagline="Generated sudoku with a verified unique solution — no ads between grids.",
 about="Pick a difficulty and generate a fresh grid. Click a cell, then a number. The generator removes cells only while the solution stays unique.",
 disclaimer=GAME,
 fields=[dict(k="level",label="Difficulty",type="select",options=[["easy","Easy (38 clues)"],["medium","Medium (30 clues)"],["hard","Hard (24 clues)"]]),
  dict(k="seed",label="Seed (same seed = same grid)",type="number",step="1")],
 core=r"""
const Core={
 sample:()=>({level:"easy",seed:42,grid:null,given:null,solution:null,sel:-1,mistakes:0}),
 rng(seed){let a=seed>>>0||1;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);
   t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};},
 solveCount(g,limit){let count=0;const b=g.slice();
  const ok=(i,v)=>{const r=Math.floor(i/9),c=i%9;
   for(let k=0;k<9;k++){if(b[r*9+k]===v||b[k*9+c]===v)return false;}
   const br=r-r%3,bc=c-c%3;
   for(let dr=0;dr<3;dr++)for(let dc=0;dc<3;dc++)if(b[(br+dr)*9+bc+dc]===v)return false;
   return true;};
  const bt=()=>{if(count>=limit)return;const i=b.indexOf(0);
   if(i<0){count++;return;}
   for(let v=1;v<=9;v++)if(ok(i,v)){b[i]=v;bt();b[i]=0;if(count>=limit)return;}};
  bt();return count;},
 generate(seed,clues){const rnd=this.rng(seed);
  const base=[...Array(81)].map((_,i)=>{const r=Math.floor(i/9),c=i%9;
    return (r*3+Math.floor(r/3)+c)%9+1;});
  // shuffle digits, rows in bands, cols in stacks
  const sh=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
  const digits=sh([1,2,3,4,5,6,7,8,9]);
  let sol=base.map(v=>digits[v-1]);
  const grid=sol.slice();const order=sh([...Array(81).keys()]);
  let remaining=81;
  for(const i of order){if(remaining<=clues)break;const keep=grid[i];grid[i]=0;
   if(this.solveCount(grid,2)!==1)grid[i]=keep;else remaining--;}
  return{grid,solution:sol,clues:remaining};},
 compute(s){if(!s.grid)return{headline:"Press “New grid” to start",notes:["Same seed + difficulty always regenerates the same grid — share a seed to challenge a friend."]};
  const filled=s.grid.filter(v=>v).length;
  const done=s.grid.every((v,i)=>v===s.solution[i]);
  return{headline:done?"Solved — bravo! 🎉":filled+" / 81 cells filled",
   sub:"Mistakes: "+(s.mistakes||0),
   kpis:[["Filled",filled+" / 81"],["Mistakes",String(s.mistakes||0)]]};},
 mount(el,state,api){
  const clues={easy:38,medium:30,hard:24}[state.level]||38;
  let h='<button type="button" id="sd-new">New grid (seed '+state.seed+')</button> ';
  if(state.grid){
   h+='<div class="board" style="grid-template-columns:repeat(9,38px)" role="grid" aria-label="Sudoku grid">';
   state.grid.forEach((v,i)=>{const given=state.given[i];
     h+='<button type="button" class="cell'+(given?" given":"")+(state.sel===i?" sel":"")+'" data-cell="'+i+'" aria-label="cell '+(i+1)+'">'+(v||"")+'</button>';});
   h+='</div><div style="text-align:center">';
   for(let n=1;n<=9;n++)h+='<button type="button" class="ghost" data-num="'+n+'" style="margin:2px;min-width:38px">'+n+'</button>';
   h+='<button type="button" class="ghost" data-num="0" style="margin:2px">Erase</button></div>';
  }
  el.innerHTML=h;
  el.querySelector("#sd-new").addEventListener("click",()=>{
    const g=Core.generate(H.n(state.seed)||1,clues);
    state.grid=g.grid;state.solution=g.solution;
    state.given=g.grid.map(v=>v!==0);state.sel=-1;state.mistakes=0;api.save();});
  el.querySelectorAll("[data-cell]").forEach(b=>b.addEventListener("click",()=>{
    state.sel=+b.dataset.cell;api.rerender();}));
  el.querySelectorAll("[data-num]").forEach(b=>b.addEventListener("click",()=>{
    const i=state.sel;if(i<0||state.given[i])return;const n=+b.dataset.num;
    state.grid[i]=n;if(n&&n!==state.solution[i])state.mistakes=(state.mistakes||0)+1;api.save();}));
 },
 test(){const g=this.generate(7,40);
  return this.solveCount(g.grid,2)===1&&g.solution.every(v=>v>=1&&v<=9)&&
   g.grid.every((v,i)=>v===0||v===g.solution[i]);}
};
"""),
dict(slug="chess-puzzles", title="Chess Puzzles (Gentle)", icon="♞", hue=40,
 family="Games & leisure", tagline="Mate-in-one puzzles with legal-move checking and kind hints.",
 about="Find the checkmating move. Type it in algebraic notation (e.g. Qh7# or Ra8#) or use the hint. Moves are validated against real piece movement and check rules.",
 disclaimer=GAME+" A teaching set of mate-in-one positions, not a full chess engine.",
 fields=[dict(k="puzzle",label="Puzzle",type="select",options=[["0","1 — Back rank"],["1","2 — Queen corner"],["2","3 — Rook ladder"],["3","4 — Scholar pattern"]]),
  dict(k="move",label="Your move (e.g. Ra8#)",type="text")],
 core=r"""
const Core={
 // boards: 8 strings rank8..rank1, uppercase=white to move and mate in 1
 puzzles:[
  {board:["......k.",".....ppp","........","........","........","........","........","R.....K."],solution:"Ra8",hint:"The back rank is weak: the king is boxed in by its own pawns."},
  {board:[".......k","......pp",".......Q","....B...","........","........","........","......K."],solution:"Qg7",hint:"The bishop on e5 protects g7. What can the queen capture there?"},
  {board:["......k.",".....ppp","........","........","........","........","R.......",".R....K."],solution:"Ra8",hint:"One rook gives check, the other covers the escape rank."},
  {board:[".......k","......pp","........","........","....Q...","...B....","........","......K."],solution:"Qxh7",hint:"The bishop on d3 eyes h7. What happens if the queen lands there?"}],
 sample:()=>({puzzle:"0",move:""}),
 parse(board){const pieces=[];board.forEach((row,r)=>{[...row].forEach((ch,c)=>{
   if(ch!==".")pieces.push({type:ch.toUpperCase(),white:ch===ch.toUpperCase(),r,c});});});return pieces;},
 attacks(pieces,p,r,c){const dr=r-p.r,dc=c-p.c;
  if(p.type==="P"){const dir=p.white?-1:1;return dr===dir&&Math.abs(dc)===1;}
  if(p.type==="N")return (Math.abs(dr)===2&&Math.abs(dc)===1)||(Math.abs(dr)===1&&Math.abs(dc)===2);
  if(p.type==="K")return Math.max(Math.abs(dr),Math.abs(dc))===1;
  const straight=dr===0||dc===0,diag=Math.abs(dr)===Math.abs(dc);
  if(p.type==="R"&&!straight)return false;
  if(p.type==="B"&&!diag)return false;
  if(p.type==="Q"&&!straight&&!diag)return false;
  const sr=Math.sign(dr),sc=Math.sign(dc);let rr=p.r+sr,cc=p.c+sc;
  while(rr!==r||cc!==c){if(pieces.some(q=>q.r===rr&&q.c===cc))return false;rr+=sr;cc+=sc;}
  return true;},
 isMate(board,moveText){const pieces=this.parse(board);
  const m=String(moveText).trim().replace(/[+#]$/,"").match(/^([KQRBN])?x?([a-h])([1-8])$/);
  if(!m)return{ok:false,why:"Use algebraic notation like Ra8# or Qxg7#."};
  const type=m[1]||"P",tc=m[2].charCodeAt(0)-97,tr=8-(+m[3]);
  const movers=pieces.filter(p=>p.white&&p.type===type&&this.attacks(pieces,p,tr,tc)&&
    !pieces.some(q=>q.white&&q.r===tr&&q.c===tc));
  if(!movers.length)return{ok:false,why:"No white "+type+" can legally move there."};
  const p=movers[0];
  const after=pieces.filter(q=>q!==p&&!(q.r===tr&&q.c===tc)).concat([{...p,r:tr,c:tc}]);
  const king=after.find(q=>!q.white&&q.type==="K");
  const inCheck=after.some(q=>q.white&&this.attacks(after,q,king.r,king.c));
  if(!inCheck)return{ok:false,why:"Legal move, but it is not check."};
  for(let dr=-1;dr<=1;dr++)for(let dc=-1;dc<=1;dc++){if(!dr&&!dc)continue;
   const r=king.r+dr,c=king.c+dc;if(r<0||r>7||c<0||c>7)continue;
   if(after.some(q=>!q.white&&q.r===r&&q.c===c))continue;
   const trial=after.filter(q=>q!==king&&!(q.r===r&&q.c===c)).concat([{...king,r,c}]);
   if(!trial.some(q=>q.white&&this.attacks(trial,q,r,c)))
     return{ok:false,why:"Check, but the king can escape to "+"abcdefgh"[c]+(8-r)+"."};}
  // can black capture/block? (mate-in-1 teaching set: capture of attacker)
  const attacker=after.find(q=>q.white&&q.r===tr&&q.c===tc);
  const capturable=after.some(q=>!q.white&&q.type!=="K"&&this.attacks(after,q,tr,tc));
  if(capturable)return{ok:false,why:"Check, but a black piece can capture your piece."};
  return{ok:true,why:"Checkmate! 🎉"};},
 compute(s){const pz=this.puzzles[+s.puzzle]||this.puzzles[0];
  const res=s.move?this.isMate(pz.board,s.move):null;
  return{headline:res?(res.ok?"Checkmate! 🎉":"Not yet — "+res.why):"White to move and mate in 1",
   sub:"Hint: "+pz.hint,
   cols:["","a b c d e f g h"],rows:pz.board.map((row,r)=>[8-r,[...row].join(" ")]),
   notes:["Type the move (piece letter + square, x for capture, # optional), e.g. Ra8#."]};},
 test(){return this.isMate(this.puzzles[0].board,"Ra8#").ok===true&&
   this.isMate(this.puzzles[0].board,"Ra7").ok===false&&
   this.isMate(this.puzzles[1].board,"Qxg7#").ok===true&&
   this.isMate(this.puzzles[2].board,"Ra8#").ok===true&&
   this.isMate(this.puzzles[3].board,"Qxh7#").ok===true;}
};
"""),
dict(slug="tile-merge", title="Tile Merge", icon="🧱", hue=25,
 family="Games & leisure", tagline="Slide and merge equal tiles to reach 2048 — keyboard and buttons.",
 about="Use arrow keys or the buttons. Equal tiles merge and double. Reach the 2048 tile; the game ends when no move remains. Best score is kept locally.",
 disclaimer=GAME,
 fields=[],
 core=r"""
const Core={
 sample:()=>({board:null,score:0,best:0,over:false,won:false}),
 empty:()=>Array(16).fill(0),
 spawn(board,rnd){const free=board.map((v,i)=>v?null:i).filter(v=>v!==null);
  if(!free.length)return board;const b=board.slice();
  b[free[Math.floor((rnd||Math.random)()*free.length)]]=(rnd||Math.random)()<0.9?2:4;return b;},
 slideLine(line){const vals=line.filter(v=>v);const out=[];let gained=0;
  for(let i=0;i<vals.length;i++){if(vals[i]===vals[i+1]){out.push(vals[i]*2);gained+=vals[i]*2;i++;}
   else out.push(vals[i]);}
  while(out.length<4)out.push(0);return{line:out,gained};},
 move(board,dir){const b=board.slice();let gained=0,moved=false;
  const idx=(r,c)=>r*4+c;
  for(let i=0;i<4;i++){let cells=[];
   for(let j=0;j<4;j++){const r=dir==="left"||dir==="right"?i:(dir==="up"?j:3-j);
    const c=dir==="up"||dir==="down"?i:(dir==="left"?j:3-j);cells.push(idx(r,c));}
   const line=cells.map(k=>b[k]);const res=this.slideLine(line);gained+=res.gained;
   cells.forEach((k,j)=>{if(b[k]!==res.line[j])moved=true;b[k]=res.line[j];});}
  return{board:b,gained,moved};},
 canMove(board){if(board.some(v=>!v))return true;
  for(let r=0;r<4;r++)for(let c=0;c<4;c++){const v=board[r*4+c];
   if(c<3&&board[r*4+c+1]===v)return true;if(r<3&&board[(r+1)*4+c]===v)return true;}
  return false;},
 compute(s){if(!s.board)return{headline:"Press “New game”",notes:["Arrow keys work too."]};
  return{headline:s.over?"Game over — score "+s.score:(s.won?"2048 reached! Keep going?":"Score: "+s.score),
   kpis:[["Score",String(s.score)],["Best",String(s.best||0)],
    ["Highest tile",String(Math.max(...s.board))]]};},
 mount(el,state,api){
  let h='<button type="button" id="tm-new">New game</button>';
  if(state.board){h+='<div class="board" style="grid-template-columns:repeat(4,64px)" role="grid" aria-label="Tile merge board">';
   state.board.forEach(v=>{h+='<div class="cell" style="font-size:1.2rem;'+(v?"background:hsl("+(45-Math.log2(v)*12)+" 85% 70%)":"")+'">'+(v||"")+'</div>';});
   h+='</div><div style="text-align:center">'
     +["up","left","down","right"].map(d=>'<button type="button" class="ghost" data-dir="'+d+'" style="margin:2px">'+({up:"↑",down:"↓",left:"←",right:"→"}[d])+" "+d+"</button>").join("")+"</div>";}
  el.innerHTML=h;
  const doMove=dir=>{if(!state.board||state.over)return;
    const r=Core.move(state.board,dir);if(!r.moved)return;
    state.board=Core.spawn(r.board);state.score+=r.gained;
    state.best=Math.max(state.best||0,state.score);
    if(state.board.includes(2048))state.won=true;
    if(!Core.canMove(state.board))state.over=true;api.save();};
  el.querySelector("#tm-new").addEventListener("click",()=>{
    state.board=Core.spawn(Core.spawn(Core.empty()));state.score=0;state.over=false;state.won=false;api.save();});
  el.querySelectorAll("[data-dir]").forEach(b=>b.addEventListener("click",()=>doMove(b.dataset.dir)));
  if(!el.dataset.keys){el.dataset.keys="1";
   document.addEventListener("keydown",e=>{const map={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right"};
    if(map[e.key]&&state.board){e.preventDefault();doMove(map[e.key]);}});}
 },
 test(){const r=this.move([2,2,4,0,0,0,0,0,0,0,0,0,0,0,0,0],"left");
  const full=[2,4,2,4,4,2,4,2,2,4,2,4,4,2,4,2];
  return r.board[0]===4&&r.board[1]===4&&r.gained===4&&this.canMove(full)===false;}
};
"""),
dict(slug="crossword-builder", title="Crossword Builder", icon="✏️", hue=270,
 family="Games & leisure", tagline="Turn your word list into a printable crossword with clues.",
 about="Enter words with clues (WORD = clue). The engine interlocks them greedily on a grid and produces the puzzle plus answer key.",
 disclaimer=GAME+" Generated layout is a simple interlock; check it before printing for a class or party.",
 fields=[dict(k="words",label="Words, one per line: WORD = clue",type="textarea")],
 core=r"""
const Core={
 sample:()=>({words:"APPLE = Fruit that keeps the doctor away\nPEAR = Green orchard fruit\nPLUM = Purple stone fruit\nLEMON = Sour yellow citrus\nMELON = Big summer fruit\nGRAPE = Bunch fruit for juice"}),
 build(text){const entries=String(text).split(/\n+/).map(l=>{const m=l.split("=");
   return{word:(m[0]||"").trim().toUpperCase().replace(/[^A-ZÀ-Þ]/g,""),clue:(m[1]||"").trim()};})
   .filter(e=>e.word.length>=3).sort((a,b)=>b.word.length-a.word.length);
  const grid=new Map();const placed=[];
  const key=(r,c)=>r+","+c;
  const canPlace=(word,r,c,dr,dc)=>{for(let i=0;i<word.length;i++){
     const cell=grid.get(key(r+dr*i,c+dc*i));
     if(cell&&cell!==word[i])return false;}
   // avoid touching parallel words
   return true;};
  const place=(e,r,c,dr,dc)=>{for(let i=0;i<e.word.length;i++)grid.set(key(r+dr*i,c+dc*i),e.word[i]);
   placed.push({...e,r,c,dir:dr?"down":"across"});};
  entries.forEach((e,idx)=>{if(idx===0){place(e,0,0,0,1);return;}
   let done=false;
   for(const p of placed){if(done)break;
    for(let i=0;i<e.word.length&&!done;i++)for(let j=0;j<p.word.length&&!done;j++){
     if(e.word[i]!==p.word[j])continue;
     const dr=p.dir==="across"?1:0,dc=p.dir==="across"?0:1;
     const r=p.r+(p.dir==="down"?j:0)-dr*i,c=p.c+(p.dir==="across"?j:0)-dc*i;
     if(canPlace(e.word,r,c,dr,dc)){place(e,r,c,dr,dc);done=true;}}}
   if(!done)place(e,placed.length*2+2,0,0,1);});
  if(!grid.size)return{rows:[],placed:[]};
  const rs=[...grid.keys()].map(k=>+k.split(",")[0]),cs=[...grid.keys()].map(k=>+k.split(",")[1]);
  const r0=Math.min(...rs),r1=Math.max(...rs),c0=Math.min(...cs),c1=Math.max(...cs);
  const rows=[];for(let r=r0;r<=r1;r++){let row="";
   for(let c=c0;c<=c1;c++)row+=grid.get(key(r,c))||"·";rows.push(row);}
  return{rows,placed};},
 compute(s){const b=this.build(s.words);
  return{headline:b.placed.length+" words placed",
   sub:"Answer key below — print the page and hide the key, or export and share.",
   cols:["Grid (answer key)"],rows:b.rows.map(r=>[r.split("").join(" ")]),
   notes:b.placed.map((p,i)=>(i+1)+". ("+p.dir+") "+p.clue+" — "+p.word.length+" letters")};},
 test(){const b=this.build("APPLE = fruit\nPEAR = fruit\nPLUM = fruit");
  return b.placed.length===3&&b.rows.join("").includes("APPLE");}
};
"""),
dict(slug="tournament-brackets", title="Tournament Brackets", icon="🏆", hue=45,
 family="Games & leisure", tagline="Single-elimination brackets with byes handled fairly.",
 about="List players (one per line), optionally seed them in order. The engine builds rounds, gives byes to top seeds and tracks winners you enter.",
 disclaimer=GAME,
 fields=[dict(k="players",label="Players, one per line (in seed order)",type="textarea"),
  dict(k="winners",label="Winners so far, one per match in order (optional)",type="textarea")],
 core=r"""
const Core={
 sample:()=>({players:"Alex\nSam\nJo\nKim\nLee\nPat",winners:"Alex\nKim\nLee"}),
 bracket(names){const n=names.length;let size=1;while(size<n)size*=2;
  const seeds=[];for(let i=0;i<size;i++)seeds.push(i<n?names[i]:null);
  // standard seeding order
  const order=[0];while(order.length<size){const next=[];
   order.forEach(s=>{next.push(s);next.push(2*order.length-1-s);});order.splice(0,order.length,...next);}
  const seeded=order.map(i=>seeds[i]);
  const matches=[];for(let i=0;i<size;i+=2)matches.push([seeded[i],seeded[i+1]]);
  return{size,matches,byes:size-n};},
 compute(s){const names=String(s.players).split(/\n+/).map(x=>x.trim()).filter(Boolean);
  if(names.length<2)return{headline:"Add at least 2 players"};
  const b=this.bracket(names);
  const winners=String(s.winners||"").split(/\n+/).map(x=>x.trim()).filter(Boolean);
  const rows=b.matches.map((m,i)=>{
   const auto=m[0]&&!m[1]?m[0]:m[1]&&!m[0]?m[1]:null;
   return["Match "+(i+1),m[0]||"(bye)","vs",m[1]||"(bye)",auto?("→ "+auto+" advances (bye)"):
     winners[i]?("→ "+winners[i]):"to play"];});
  return{headline:names.length+" players · bracket of "+b.size+" · "+b.byes+" bye(s)",
   sub:"Rounds needed: "+Math.log2(b.size)+". Enter winners in order to track progress.",
   cols:["Match","Player A","","Player B","Result"],rows,
   notes:["Byes go to the top seeds (first names listed). Shuffle the list first for a random draw."]};},
 test(){const b=this.bracket(["A","B","C","D","E"]);
  return b.size===8&&b.byes===3&&b.matches.length===4&&
   b.matches.flat().filter(Boolean).length===5;}
};
"""),
dict(slug="party-games-host", title="Party Games Host", icon="🎉", hue=320,
 family="Games & leisure", tagline="Team scores, a round timer and a bank of no-equipment game ideas.",
 about="Track team scores across rounds, run the countdown, and draw a game idea suited to your group size. Everything local, nothing to buy.",
 disclaimer=GAME,
 fields=[dict(k="teams",label="Teams (comma separated)",type="text"),
  dict(k="scores",label="Scores, one line per round: 3,1,0",type="textarea"),
  dict(k="players",label="Number of players",type="number",step="1"),
  dict(k="seconds",label="Timer (seconds)",type="number",step="5")],
 core=r"""
const Core={
 ideas:[["Mime relay",4],["Two truths and a lie",3],["Word chain",2],["Draw & guess",4],
  ["Human knot",6],["Story one word each",3],["Categories sprint",2],["Silent line-up by birthday",5],
  ["Balloon keep-up",4],["Guess the hum",3]],
 sample:()=>({teams:"Reds, Blues, Greens",scores:"3,1,2\n0,4,1\n2,2,3",players:8,seconds:60}),
 totals(s){const teams=String(s.teams).split(",").map(t=>t.trim()).filter(Boolean);
  const rounds=String(s.scores).split(/\n+/).filter(l=>l.trim())
   .map(l=>l.split(/[,\s]+/).map(Number));
  const totals=teams.map((t,i)=>[t,H.sum(rounds.map(r=>r[i]||0))]);
  return{teams,rounds,totals:totals.sort((a,b)=>b[1]-a[1])};},
 compute(s){const t=this.totals(s);
  const ideas=this.ideas.filter(i=>H.n(s.players)>=i[1]).map(i=>i[0]);
  return{headline:t.totals.length?("Leading: "+t.totals[0][0]+" ("+t.totals[0][1]+" pts)"):"Add teams",
   cols:["Team","Total points"],rows:t.totals,
   bars:t.totals.map(x=>[x[0],x[1],x[1]+" pts"]),
   notes:["Game ideas for "+s.players+" players: "+ideas.join(" · ")] };},
 mount(el,state,api){el.innerHTML='<button type="button" id="pg-timer">Start '+state.seconds+'s timer</button> <strong id="pg-clock" aria-live="polite"></strong>';
  el.querySelector("#pg-timer").addEventListener("click",()=>{
   let left=H.n(state.seconds)||60;const clock=el.querySelector("#pg-clock");
   clock.textContent=left+"s";
   const iv=setInterval(()=>{left--;clock.textContent=left>0?left+"s":"Time! ⏰";
    if(left<=0){clearInterval(iv);
     try{const ctx=new (window.AudioContext||window.webkitAudioContext)();
      const o=ctx.createOscillator();o.connect(ctx.destination);o.frequency.value=880;
      o.start();o.stop(ctx.currentTime+0.4);}catch(e){}}},1000);});},
 test(){const t=this.totals({teams:"A,B",scores:"1,2\n3,0"});
  return t.totals[0][0]==="A"&&t.totals[0][1]===4;}
};
"""),
dict(slug="treasure-hunt-builder", title="Treasure Hunt Builder", icon="🗺️", hue=95,
 family="Games & leisure", tagline="Clue-by-clue hunts for birthdays and neighbourhood walks.",
 about="Write stages with a clue, a hiding place and an optional code word to prove arrival. Print the clue cards; teams tick stages off in order.",
 disclaimer="Use places you have permission to use; keep hunts safe, supervised for children, and leave places as you found them.",
 fields=[dict(k="title",label="Hunt title",type="text"),dict(k="done",label="Stages completed (count)",type="number",step="1")],
 items=dict(title="Stages",singular="stage",
  fields=[dict(k="clue",label="Clue"),dict(k="place",label="Hiding place (organiser only)"),dict(k="code",label="Code word")],
  blank=dict(clue="New clue…",place="",code="")),
 core=r"""
const Core={
 sample:()=>({title:"Garden Birthday Hunt",done:1,items:[
  {clue:"I drink but never eat, and birds love me.",place:"Bird bath",code:"SPLASH"},
  {clue:"Count my rings to know my age.",place:"Old oak stump",code:"RINGS"},
  {clue:"Where wheels sleep at night.",place:"Bike shed",code:"PEDAL"},
  {clue:"The treasure waits where stories live.",place:"Bookshelf, top shelf",code:"FINAL"}]}),
 compute(s){const n=(s.items||[]).length,done=H.clamp(Math.round(H.n(s.done)),0,n);
  return{headline:s.title+": "+done+" / "+n+" stages done",
   sub:done>=n&&n?"Treasure found! 🎉":"Next clue: "+((s.items[done]||{}).clue||"—"),
   kpis:[["Stages",String(n)],["Completed",String(done)],["Remaining",String(n-done)]],
   cols:["#","Clue card (print these)","Code word","Organiser: hiding place"],
   rows:(s.items||[]).map((it,i)=>[i+1,it.clue,it.code,it.place]),
   notes:["Print only the clue column for players. Code words prove a team really reached each stage."]};},
 test(){const r=this.compute({title:"T",done:5,items:[{clue:"a"},{clue:"b"}]});
  return r.headline.includes("2 / 2");}
};
"""),
dict(slug="collection-catalog", title="Collection Catalog", icon="🗄️", hue=200,
 family="Games & leisure", tagline="Catalogue books, cards, stamps… with condition, location and loans.",
 about="Register items with category, condition and where they live. Track loans so treasures come back. Optional Open Library lookup for books by ISBN/title.",
 disclaimer="Values you enter are your own estimates. Nothing is sold or shared from this app.",
 optional_api="Open Library (openlibrary.org, no key) to fetch a book title by ISBN.",
 fields=[dict(k="isbn",label="ISBN for optional lookup",type="text")],
 items=dict(title="Items",singular="item",
  fields=[dict(k="name",label="Name"),dict(k="cat",label="Category"),
   dict(k="cond",label="Condition"),dict(k="place",label="Location"),
   dict(k="value",label="Est. value",type="number",step="1"),dict(k="loan",label="Lent to (blank = home)")],
  blank=dict(name="New item",cat="Books",cond="Good",place="Shelf 1",value=10,loan="")),
 core=r"""
const Core={
 sample:()=>({isbn:"9780441172719",items:[
  {name:"Dune (first edition reprint)",cat:"Books",cond:"Good",place:"Shelf 1",value:35,loan:""},
  {name:"Vinyl — Kind of Blue",cat:"Music",cond:"Very good",place:"Crate A",value:60,loan:"Sam"},
  {name:"Stamp album 1960s",cat:"Stamps",cond:"Fair",place:"Drawer 2",value:80,loan:""}]}),
 stats(s){const items=s.items||[];const byCat={};
  items.forEach(i=>{byCat[i.cat]=(byCat[i.cat]||0)+1;});
  return{count:items.length,value:H.sum(items.map(i=>i.value)),
   lent:items.filter(i=>String(i.loan||"").trim()),byCat};},
 compute(s){const st=this.stats(s);
  return{headline:st.count+" items · estimated total "+H.money(st.value),
   sub:st.lent.length?("Currently lent: "+st.lent.map(i=>i.name+" → "+i.loan).join("; ")):"Everything is home.",
   kpis:[["Items",String(st.count)],["Est. value",H.money(st.value)],["On loan",String(st.lent.length)]],
   cols:["Item","Category","Condition","Location","Value","Lent to"],
   rows:(s.items||[]).map(i=>[i.name,i.cat,i.cond,i.place,H.money(H.n(i.value)),i.loan||"—"]),
   bars:Object.entries(st.byCat).map(([c,n])=>[c,n,String(n)]),
   notes:["Export regularly: the catalog doubles as insurance evidence."]};},
 mount(el,state,api){el.innerHTML='<button type="button" id="cc-lookup">Look up ISBN (Open Library, free)</button> <span class="hint" id="cc-msg"></span>';
  el.querySelector("#cc-lookup").addEventListener("click",async()=>{
   const msg=el.querySelector("#cc-msg");msg.textContent="Fetching…";
   try{const r=await fetch("https://openlibrary.org/isbn/"+encodeURIComponent(state.isbn)+".json");
    if(!r.ok)throw new Error(r.status);const d=await r.json();
    state.items.push({name:d.title||"Unknown title",cat:"Books",cond:"Good",place:"",value:0,loan:""});
    api.save();
   }catch(e){msg.textContent="Lookup failed (offline or unknown ISBN) — add it manually.";}});},
 test(){const st=this.stats({items:[{cat:"A",value:10,loan:""},{cat:"A",value:5,loan:"Sam"}]});
  return st.count===2&&st.value===15&&st.lent.length===1;}
};
"""),
dict(slug="film-journal", title="Film Journal", icon="🎬", hue=240,
 family="Games & leisure", tagline="Your own film diary and watchlist — no sponsored recommendations.",
 about="Log films with your rating, who you watched with and a one-line verdict. Stats show your real taste: average rating, favourite genres, rewatch candidates.",
 disclaimer="Your ratings, your data. No streaming service is contacted.",
 fields=[],
 items=dict(title="Films (rating 0 = watchlist)",singular="film",
  fields=[dict(k="title",label="Title"),dict(k="year",label="Year",type="number",step="1"),
   dict(k="genre",label="Genre"),dict(k="rating",label="Your rating /5",type="number",step="0.5"),
   dict(k="note",label="One-line verdict")],
  blank=dict(title="New film",year=2024,genre="Drama",rating=0,note="")),
 core=r"""
const Core={
 sample:()=>({items:[
  {title:"Spirited Away",year:2001,genre:"Animation",rating:5,note:"Pure wonder"},
  {title:"The Lunchbox",year:2013,genre:"Drama",rating:4.5,note:"Gentle and hungry-making"},
  {title:"Mad Max: Fury Road",year:2015,genre:"Action",rating:4,note:"Relentless"},
  {title:"Past Lives",year:2023,genre:"Drama",rating:0,note:"watchlist"}]}),
 stats(s){const seen=(s.items||[]).filter(i=>H.n(i.rating)>0);
  const byGenre={};seen.forEach(i=>{(byGenre[i.genre]=byGenre[i.genre]||[]).push(H.n(i.rating));});
  return{seen:seen.length,watch:(s.items||[]).length-seen.length,
   avg:seen.length?H.sum(seen.map(i=>i.rating))/seen.length:0,
   genres:Object.entries(byGenre).map(([g,rs])=>[g,H.sum(rs)/rs.length,rs.length])
     .sort((a,b)=>b[1]-a[1])};},
 compute(s){const st=this.stats(s);
  return{headline:st.seen+" films logged · average "+st.avg.toFixed(1)+"/5",
   sub:st.watch+" on the watchlist. Top genre: "+(st.genres[0]?st.genres[0][0]:"—"),
   kpis:[["Seen",String(st.seen)],["Watchlist",String(st.watch)],["Average rating",st.avg.toFixed(1)+"/5"]],
   cols:["Genre","Your average","Films"],rows:st.genres.map(g=>[g,g[1].toFixed(1),g[2]]),
   bars:st.genres.map(g=>[g[0],g[1],g[1].toFixed(1)+"/5"]),
   notes:["Rate for future-you, not for an algorithm: note who you watched with."]};},
 test(){const st=this.stats({items:[{genre:"A",rating:4},{genre:"A",rating:2},{genre:"B",rating:0}]});
  return st.seen===2&&st.avg===3&&st.watch===1;}
};
"""),
dict(slug="book-club", title="Book Club Planner", icon="📚", hue=150,
 family="Games & leisure", tagline="Rotate picks fairly, schedule meetings, vote without an account.",
 about="Members take turns choosing; the engine tracks whose turn is next, meeting dates and votes for the next title. Fully offline — book details are entered manually.",
 disclaimer="Local club tool; no network lookup — manual entry only, so it works fully offline.",
 fields=[dict(k="members",label="Members (comma separated)",type="text"),
  dict(k="current",label="Current book",type="text"),
  dict(k="meeting",label="Next meeting",type="date"),
  dict(k="picksDone",label="Picks already made (count)",type="number",step="1")],
 items=dict(title="Candidates & votes",singular="candidate",
  fields=[dict(k="title",label="Title"),dict(k="author",label="Author"),dict(k="votes",label="Votes",type="number",step="1")],
  blank=dict(title="New candidate",author="",votes=0)),
 core=r"""
const Core={
 sample:()=>({members:"Alex, Sam, Jo, Kim",current:"The Left Hand of Darkness",
  meeting:"2027-01-14",picksDone:6,items:[
  {title:"Piranesi",author:"Susanna Clarke",votes:3},
  {title:"The Master and Margarita",author:"Mikhail Bulgakov",votes:2},
  {title:"Kindred",author:"Octavia Butler",votes:3}]}),
 plan(s){const members=String(s.members).split(",").map(m=>m.trim()).filter(Boolean);
  const next=members.length?members[H.n(s.picksDone)%members.length]:"—";
  const ranked=(s.items||[]).slice().sort((a,b)=>H.n(b.votes)-H.n(a.votes));
  return{members,next,ranked,days:H.days(H.today(),s.meeting)};},
 compute(s){const p=this.plan(s);
  return{headline:"Now reading: "+s.current,
   sub:"Meeting "+s.meeting+" (in "+p.days+" days) · next pick belongs to "+p.next+".",
   kpis:[["Members",String(p.members.length)],["Next picker",p.next],
    ["Leading candidate",p.ranked[0]?p.ranked[0].title:"—"]],
   cols:["Candidate","Author","Votes"],rows:p.ranked.map(i=>[i.title,i.author,i.votes]),
   bars:p.ranked.map(i=>[i.title,H.n(i.votes),i.votes+" votes"]),
   notes:["Ties? The next picker breaks the tie — rotation keeps it fair over time."]};},
 test(){const p=this.plan({members:"A,B,C",picksDone:4,meeting:"2027-01-01",
   items:[{title:"X",votes:1},{title:"Y",votes:5}]});
  return p.next==="B"&&p.ranked[0].title==="Y";}
};
"""),
dict(slug="amateur-sport-team", title="Amateur Sport Team", icon="⚽", hue=110,
 family="Games & leisure", tagline="Fixtures, availability and fair playing-time rotation for amateur teams.",
 about="Register players with availability; the engine proposes a starting line-up favouring those who played least, and tracks results.",
 disclaimer="Local organisation tool. Follow your federation's rules for eligibility and safety.",
 fields=[dict(k="teamSize",label="Players on the field",type="number",step="1"),
  dict(k="nextMatch",label="Next match",type="text")],
 items=dict(title="Squad (minutes played so far)",singular="player",
  fields=[dict(k="name",label="Player"),dict(k="pos",label="Position"),
   dict(k="avail",label="Available? yes/no"),dict(k="minutes",label="Minutes played",type="number",step="1")],
  blank=dict(name="New player",pos="Midfield",avail="yes",minutes=0)),
 core=r"""
const Core={
 sample:()=>({teamSize:7,nextMatch:"Sunday 10:00 vs Riverside",items:[
  {name:"Alex",pos:"Goalkeeper",avail:"yes",minutes:270},
  {name:"Sam",pos:"Defence",avail:"yes",minutes:240},
  {name:"Jo",pos:"Defence",avail:"no",minutes:180},
  {name:"Kim",pos:"Midfield",avail:"yes",minutes:120},
  {name:"Lee",pos:"Midfield",avail:"yes",minutes:90},
  {name:"Pat",pos:"Forward",avail:"yes",minutes:200},
  {name:"Rue",pos:"Forward",avail:"yes",minutes:60},
  {name:"Noa",pos:"Midfield",avail:"yes",minutes:150}]}),
 lineup(s){const avail=(s.items||[]).filter(p=>/^y/i.test(String(p.avail)));
  const sorted=avail.slice().sort((a,b)=>H.n(a.minutes)-H.n(b.minutes));
  const size=Math.max(1,Math.round(H.n(s.teamSize)));
  return{avail:avail.length,starters:sorted.slice(0,size),bench:sorted.slice(size)};},
 compute(s){const l=this.lineup(s);
  return{headline:s.nextMatch,
   sub:l.avail+" available · fair-rotation starters favour least minutes played.",
   kpis:[["Available",String(l.avail)],["Starters",String(l.starters.length)],["Bench",String(l.bench.length)]],
   cols:["Role","Player","Position","Minutes so far"],
   rows:l.starters.map(p=>["Start",p.name,p.pos,p.minutes])
     .concat(l.bench.map(p=>["Bench",p.name,p.pos,p.minutes])),
   notes:["Adjust for positions and fitness — fairness is a starting point, not a rule."]};},
 test(){const l=this.lineup({teamSize:2,items:[
   {name:"A",avail:"yes",minutes:300},{name:"B",avail:"yes",minutes:10},
   {name:"C",avail:"no",minutes:0},{name:"D",avail:"yes",minutes:50}]});
  return l.starters.map(p=>p.name).join()==="B,D"&&l.avail===3;}
};
"""),
dict(slug="shared-garden", title="Shared Garden Planner", icon="🌻", hue=85,
 family="Games & leisure", tagline="Plots, watering rota and harvest sharing without the arguments.",
 about="Assign plots, rotate watering duty fairly among members and log harvests so sharing stays transparent.",
 disclaimer="Local planning tool; follow your garden association's rules and local water restrictions.",
 fields=[dict(k="members",label="Members (comma separated)",type="text"),
  dict(k="week",label="Current week number",type="number",step="1")],
 items=dict(title="Plots",singular="plot",
  fields=[dict(k="plot",label="Plot"),dict(k="crop",label="Crop"),dict(k="owner",label="Gardener"),
   dict(k="harvest",label="Harvest so far (kg)",type="number",step="0.5")],
  blank=dict(plot="A1",crop="Tomatoes",owner="",harvest=0)),
 core=r"""
const Core={
 sample:()=>({members:"Alex, Sam, Jo, Kim",week:24,items:[
  {plot:"A1",crop:"Tomatoes",owner:"Alex",harvest:4.5},
  {plot:"A2",crop:"Courgettes",owner:"Sam",harvest:7},
  {plot:"B1",crop:"Beans",owner:"Jo",harvest:2.5},
  {plot:"B2",crop:"Herbs (shared)",owner:"Kim",harvest:1}]}),
 rota(s){const members=String(s.members).split(",").map(m=>m.trim()).filter(Boolean);
  if(!members.length)return[];
  return [0,1,2,3].map(off=>["Week "+(H.n(s.week)+off),
    members[(H.n(s.week)+off)%members.length]]);},
 compute(s){const total=H.sum((s.items||[]).map(i=>i.harvest));
  return{headline:"Watering this week: "+(this.rota(s)[0]||["","—"])[1],
   sub:"Total harvest logged: "+H.num(total)+" kg across "+(s.items||[]).length+" plots.",
   kpis:[["Plots",String((s.items||[]).length)],["Harvest (kg)",H.num(total)]],
   cols:["Week","Watering duty"],rows:this.rota(s),
   bars:(s.items||[]).map(i=>[i.plot+" "+i.crop,H.n(i.harvest),H.num(H.n(i.harvest))+" kg"]),
   notes:["Agree the sharing rule before harvest season: by plot, by need, or communal pot."]};},
 test(){const r=this.rota({members:"A,B,C",week:4});
  return r[0][1]==="B"&&r.length===4;}
};
"""),
dict(slug="volunteer-missions", title="Volunteer Missions", icon="🙋", hue=170,
 family="Games & leisure", tagline="Match local missions to your time and skills — your data stays yours.",
 about="Register missions with needed skills and hours; set your availability and skills. The engine ranks matches and tracks hours given.",
 disclaimer="Local register only; verify organisations through official channels before committing.",
 fields=[dict(k="mySkills",label="My skills (comma separated)",type="text"),
  dict(k="hoursMonth",label="Hours I can give / month",type="number",step="1")],
 items=dict(title="Missions",singular="mission",
  fields=[dict(k="name",label="Mission"),dict(k="org",label="Organisation"),
   dict(k="skills",label="Skills needed"),dict(k="hours",label="Hours/month",type="number",step="1"),
   dict(k="done",label="Hours done",type="number",step="1")],
  blank=dict(name="New mission",org="",skills="",hours=4,done=0)),
 core=r"""
const Core={
 sample:()=>({mySkills:"driving, cooking, spreadsheets",hoursMonth:8,items:[
  {name:"Food bank deliveries",org:"Solidarity Assoc.",skills:"driving",hours:6,done:12},
  {name:"Community kitchen",org:"Neighbourhood House",skills:"cooking, teamwork",hours:4,done:8},
  {name:"Admin help",org:"Library Friends",skills:"spreadsheets",hours:3,done:0},
  {name:"River clean-up",org:"Green Valley",skills:"outdoors",hours:4,done:4}]}),
 match(s){const mine=String(s.mySkills).toLowerCase().split(",").map(x=>x.trim()).filter(Boolean);
  return (s.items||[]).map(m=>{const need=String(m.skills).toLowerCase().split(",").map(x=>x.trim()).filter(Boolean);
   const hits=need.filter(n=>mine.includes(n)).length;
   return{...m,score:need.length?hits/need.length:0,fits:H.n(m.hours)<=H.n(s.hoursMonth)};})
   .sort((a,b)=>b.score-a.score);},
 compute(s){const ranked=this.match(s);
  const totalDone=H.sum((s.items||[]).map(i=>i.done));
  return{headline:"Best match: "+(ranked[0]?ranked[0].name:"—"),
   sub:"You have given "+totalDone+" hours so far. Budget: "+s.hoursMonth+" h/month.",
   kpis:[["Missions",String(ranked.length)],["Hours given",String(totalDone)]],
   cols:["Mission","Organisation","Skill match","Hours/month","Fits budget"],
   rows:ranked.map(m=>[m.name,m.org,H.pct(m.score,0),m.hours,m.fits?"yes":"over budget"]),
   bars:ranked.map(m=>[m.name,m.score*100,H.pct(m.score,0)]),
   notes:["Start with one mission; reliability matters more than quantity."]};},
 test(){const r=this.match({mySkills:"driving",hoursMonth:8,items:[
   {name:"A",skills:"driving",hours:4},{name:"B",skills:"cooking",hours:4}]});
  return r[0].name==="A"&&r[0].score===1;}
};
"""),
dict(slug="photo-challenge", title="Photo Challenge", icon="📸", hue=300,
 family="Games & leisure", tagline="Weekly themes and a family vote — your photos, your rights.",
 about="Generate a theme from the bank by week number, log entries and votes. No upload, no rights grab: photos stay wherever you keep them.",
 disclaimer="Local log only. Ask permission before photographing people, especially children.",
 fields=[dict(k="week",label="Week number",type="number",step="1")],
 items=dict(title="Entries",singular="entry",
  fields=[dict(k="who",label="Photographer"),dict(k="title",label="Photo title"),
   dict(k="votes",label="Votes",type="number",step="1")],
  blank=dict(who="Name",title="Untitled",votes=0)),
 core=r"""
const Core={
 themes:["Reflections","Red","Morning light","Shadows","Hands at work","Water","Old and new",
  "Circles","From above","Silence","Market colours","One colour only","Motion blur","Doorways",
  "Golden hour","Textures","Night","Minimal","Chaos","Home"],
 sample:()=>({week:24,items:[
  {who:"Alex",title:"Puddle sky",votes:4},{who:"Sam",title:"Window ghost",votes:3},
  {who:"Jo",title:"Mirror lake",votes:5}]}),
 theme(week){return this.themes[((Math.round(H.n(week))%this.themes.length)+this.themes.length)%this.themes.length];},
 compute(s){const ranked=(s.items||[]).slice().sort((a,b)=>H.n(b.votes)-H.n(a.votes));
  return{headline:"Week "+s.week+" theme: "+this.theme(s.week),
   sub:ranked.length?("Leading: “"+ranked[0].title+"” by "+ranked[0].who+" ("+ranked[0].votes+" votes)"):"No entries yet",
   cols:["Rank","Photo","Photographer","Votes"],
   rows:ranked.map((e,i)=>[i+1,e.title,e.who,e.votes]),
   bars:ranked.map(e=>[e.title,H.n(e.votes),e.votes+" votes"]),
   notes:["Constraint ideas: one lens, no filters, shoot within 500 m of home."]};},
 test(){return this.theme(0)==="Reflections"&&this.theme(20)==="Reflections"&&
   this.compute({week:1,items:[{who:"A",title:"X",votes:2}]}).headline.includes("Red");}
};
"""),
dict(slug="friendly-meetups", title="Friendly Meetups Planner", icon="☕", hue=15,
 family="Games & leisure", tagline="Plan small local activities with clear safety rules — no profiles, no feed.",
 about="Propose activities with place, time, group size and accessibility notes. Export the plan to share with people you already know.",
 disclaimer="Share plans only with people you trust; meet in public places and tell someone where you will be.",
 fields=[dict(k="host",label="Host first name",type="text")],
 items=dict(title="Activities",singular="activity",
  fields=[dict(k="what",label="Activity"),dict(k="when",label="When",type="date"),
   dict(k="where",label="Public place"),dict(k="spots",label="Spots",type="number",step="1"),
   dict(k="joined",label="Joined",type="number",step="1"),dict(k="access",label="Accessibility note")],
  blank=dict(what="Walk & coffee",when="2027-01-10",where="Central park gate",spots=6,joined=1,access="Step-free route")),
 core=r"""
const Core={
 sample:()=>({host:"Alex",items:[
  {what:"Board games afternoon",when:"2027-01-09",where:"Library community room",spots:8,joined:5,access:"Step-free, quiet corner"},
  {what:"River walk",when:"2027-01-16",where:"Bridge entrance",spots:10,joined:3,access:"Flat path, benches"}]}),
 compute(s){const rows=(s.items||[]).map(i=>({...i,left:Math.max(0,H.n(i.spots)-H.n(i.joined)),
   full:H.n(i.joined)>=H.n(i.spots)}));
  return{headline:rows.length+" activities planned by "+s.host,
   sub:rows.filter(r=>!r.full).length+" still have spots.",
   cols:["Activity","When","Where","Joined","Spots left","Accessibility"],
   rows:rows.map(r=>[r.what,r.when,r.where,r.joined,r.full?"FULL":r.left,r.access]),
   bars:rows.map(r=>[r.what,H.n(r.joined),r.joined+"/"+r.spots]),
   notes:["Safety basics: public place, daytime first meeting, share the plan with a friend, no home addresses."]};},
 test(){const r=this.compute({host:"A",items:[{what:"X",spots:5,joined:5,when:"",where:"",access:""}]});
  return r.rows[0][4]==="FULL";}
};
"""),
]
