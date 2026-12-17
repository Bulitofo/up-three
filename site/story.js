'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const pct=(v,d=1)=>(v*100).toFixed(d)+'%', num=n=>n.toLocaleString('en-US');
const signed=(x,d=0)=>(x<0?'−':x>0?'+':'')+Math.abs(x).toFixed(d);
const ink='#102421',green='#106750',rust='#ad3f15',mint='#a3efd1',orange='#ff8553';
const svg=(w,h,label,content)=>`<svg role="img" aria-label="${label}" width="100%" viewBox="0 0 ${w} ${h}">${content}</svg>`;
const line=(x,y,X,Y,c,t=1,extra='')=>`<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" stroke="${c}" stroke-width="${t}" ${extra}/>`;
const txt=(x,y,s,anchor='start',c=ink,cls='')=>`<text x="${x}" y="${y}" text-anchor="${anchor}" class="${cls}" style="fill:${c}">${s}</text>`;
const dot=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
const measure=s=>Math.max(258,Math.round($(s).getBoundingClientRect().width));
const pad=n=>String(n).padStart(2,'0');
const clock=t=>Math.floor((600-t)/60)+':'+pad((600-t)%60);
const games=STUDY.games, scrub=$('#scrub');
let picked=false,frame=0;
function pathChart(){
 const w=measure('#paths'),h=Math.round(Math.max(215,Math.min(315,w*.48)));
 const end=+scrub.max,t=+scrub.value, X=s=>38+(w-94)*s/end, Y=m=>26+(9-m)*(h-86)/12;
 let a='';
 for(let m=-3;m<=9;m+=3){
   a+=line(38,Y(m),X(end),Y(m),m===0?'#acbfb7':'#3c5750',1,m===0?'stroke-dasharray="4 3"':'');
   a+=txt(26,Y(m)+5,m===0?'Tie':signed(m),'end','#cad9d2');
 }
 for(let k=0;k<=end;k+=end===300?60:120){
   if(w<345 && k>0 && k<end && k%(end===300?120:240)!==0)continue;
   a+=txt(X(k),h-14,clock(k),'middle','#cad9d2');
 }
 if(picked)a+=line(X(300),10,X(300),h-59,'#bbc9c4',1,'stroke-dasharray="3 4"')+txt(X(300),12,'5:00','middle','#e2eee8');
 const live=games.map(g=>g.steps.filter(row=>row[0]<=t).at(-1));
 games.forEach((g,j)=>{
   const color=j===0?mint:orange;
   function stair(limit){
     const d=g.steps.filter(r=>r[0]<=limit).map(([s,h,a],i)=>(i===0?'M'+X(s)+' '+Y(h-a):'H'+X(s)+'V'+Y(h-a))).join('')+'H'+X(limit);
     return `<path fill="none" d="${d}" stroke="${color}" stroke-width="${w<400?3:4}" stroke-linejoin="round"/>`;
   }
   if(t<end)a+='<g opacity=".20">'+stair(end)+'</g>';
   a+=stair(t);
   const m=g.steps[0][1]-g.steps[0][2];
   a+=txt(44,Y(m)+(j===0?19:-10),g.name,'start',color,'marker');
 });
 a+=line(X(t),23,X(t),h-59,'#edf4f0',1,'stroke-dasharray="3 3"');
 const diffs=live.map(r=>r[1]-r[2]);
 diffs.forEach((m,j)=>{
   if(j && diffs[0]===m)return;
   const c=diffs[0]===diffs[1]?'#fff':(j?orange:mint);
   a+=dot(X(t),Y(m),7,ink)+dot(X(t),Y(m),5,c);
   if(t===end)a+=txt(X(t)+12,Y(m)+5,signed(m),'start',c,'marker');
 });
 $('#clock').textContent=clock(t);
 scrub.setAttribute('aria-valuetext',clock(t)+' left');
 $('#paths').innerHTML=svg(w,h,'Fourth-quarter margin. Virginia Tech began down three and Maryland up nine. At 5:00 both led by three.'+(picked?' Both won.':''),a);
 $('#scores').innerHTML=games.map((g,j)=>`<div><b class="${j?'orange':'mint'}">${g.name}</b><span class="score">${live[j][1]}–${live[j][2]}</span><small>vs. ${g.opponent} · ${g.day}</small></div>`).join('');
}
function pause(){cancelAnimationFrame(frame);frame=0;$('#replay').textContent='Replay'}
function play(){
 if(frame){pause();return}
 let start=performance.now();scrub.value=0;$('#replay').textContent='Pause';
 const tick=now=>{
   scrub.value=Math.min(+scrub.max,Math.floor((now-start)/18));pathChart();
   if(+scrub.value===+scrub.max)pause();else frame=requestAnimationFrame(tick);
 };
 frame=requestAnimationFrame(tick);
}
$('#replay').onclick=play;
scrub.oninput=()=>{pause();pathChart()};
function jump(e){
 const rect=$('#paths').getBoundingClientRect();pause();
 scrub.value=Math.round((e.clientX-rect.left-38)/(rect.width-94)*scrub.max);
 pathChart();
}
$('#paths').onpointerdown=e=>{$('#paths').setPointerCapture(e.pointerId);jump(e)};
$('#paths').onpointermove=e=>{if(e.buttons===1)jump(e)};
function select(btn,list){$$(list).forEach(b=>b.setAttribute('aria-pressed',b===btn?'true':'false'))}
$$('[data-pick]').forEach(b=>b.onclick=()=>{
 select(b,'[data-pick]');pause();picked=true;scrub.max=600;scrub.value=600;pathChart();
 $('#answer').innerHTML='<strong>Both held on.</strong> Virginia Tech won 73–69 and Maryland won 72–66. Two games can’t settle the question. Let’s look at 1,575.';
});
let sorting='change',manual=false;
function split(type){
 sorting=type;
 select($('[data-sort="'+type+'"]'),'[data-sort]');
 const labels=type==='change'?['Gained 2+ points','Little change (±1)','Lost 2+ points']:['Rated 50+ higher','Within 50 points','Rated 50+ lower'];
 let html='';
 const held=$('#hold').checked;
 $('#timeScope').textContent=held?'490 games in seasons ending 2025 and 2026. Smaller samples produce wider intervals.':'All 1,575 games in seasons ending 2020–26.';
 const rows=STUDY.groups.filter(r=>r.split===(held?'test':'all') && r.axis===type).reverse();
 rows.forEach((r,i)=>{
   html+=`<div class="group"><div class="rowtop"><span>${labels[i]}</span><small>${r.wins} of ${r.n}</small><b>${pct(r.rate)}</b></div><canvas class="dots" role="img" aria-label="${r.wins} wins, ${r.n-r.wins} losses. 95% interval ${pct(r.lo)} to ${pct(r.hi)}."></canvas><div class="tinydata">95% interval · ${pct(r.lo)} to ${pct(r.hi)}</div></div>`;
 });
 $('#splitChart').innerHTML=html;
 $$('.dots').forEach((canvas,i)=>{
  const r=rows[i],w=Math.max(canvas.clientWidth,10),h=46,scale=Math.min(devicePixelRatio||1,3);
  canvas.width=w*scale;canvas.height=h*scale;const ctx=canvas.getContext('2d');ctx.scale(scale,scale);
  // Same row count across the three strips. A final column can be partially filled.
  const nrow=held?3:6,ncol=Math.ceil(r.n/nrow),dx=(w-4)/ncol,dy=held?9:5;
  for(let k=0;k<r.n;k++){
   ctx.fillStyle=k<r.wins?green:'#c5582c';
   ctx.beginPath();ctx.arc(2+(Math.floor(k/nrow)+.5)*dx,5+(k%nrow)*dy,Math.min(held?3:2.04,dx*.41),0,2*Math.PI);ctx.fill();
  }
  ctx.lineWidth=1.5;ctx.strokeStyle=ink;ctx.beginPath();
  const x=v=>2+v*(w-4);
  ctx.moveTo(x(r.lo),39);ctx.lineTo(x(r.hi),39);
  for(const v of [r.lo,r.hi]){ctx.moveTo(x(v),35);ctx.lineTo(x(v),43)}ctx.stroke();
  ctx.fillStyle=ink;ctx.beginPath();ctx.arc(x(r.rate),39,3,0,2*Math.PI);ctx.fill();
 });
}
$$('[data-sort]').forEach(b=>b.onclick=()=>{manual=true;split(b.dataset.sort)});
$('#hold').onchange=()=>split(sorting);
function scrollScene(){
 const doc=document.documentElement;$('#progress').style.width=(100*scrollY/Math.max(1,doc.scrollHeight-innerHeight))+'%';
 if(manual || innerWidth<=840)return;
 const next=$('#prior').getBoundingClientRect().top<innerHeight*.51?'strength':'change';
 if(next!==sorting)split(next);
}
window.addEventListener('scroll',scrollScene,{passive:true});
const band=(x,lo,hi,color)=>`<div class="band" aria-hidden="true" style="color:${color}"><u style="left:50%"></u><i style="left:${lo*100}%;width:${100*(hi-lo)}%"></i><b style="left:${100*x}%"></b></div>`;
const axis='<div class="rateaxis" aria-hidden="true"><span>0%</span><span>50%</span><span>100%</span></div>';
const pred=(b,m,v,e,d)=>1/(1+Math.exp(-b[0]*m-b[1]*v-b[2]*e/100-b[3]*d));
function quantile(a,p){
 const j=(a.length-1)*p,i=Math.floor(j);return a[i]+(j-i)*(a[i+1]-a[i]);
}
function interval(a){const z=a.slice().sort((u,v)=>u-v);return [quantile(z,.025),quantile(z,.975)]}
function simulate(){
 const m=+$('#lead').value,d=+$('#run').value,g=+$('#rating').value,v=+$('#venue').value;
 $('#leadText').textContent=signed(m);$('#runText').textContent='A '+signed(d)+' / B '+signed(-d);
 $('#ratingText').textContent='A '+signed(g)+' / B '+signed(-g);
 let html='',out=[],draws=[];
 [1,-1].forEach((s,i)=>{
   const col=i?orange:mint;
   const f=b=>pred(b,m,v,s*g,s*d);
   const x=f(STUDY.models.coefficients.path);out.push(x);
   const a=STUDY.draws.map(f);draws.push(a);
   const [lo,hi]=interval(a);
   html+=`<div class="simhead" style="color:${col}"><b>Team ${i?'B':'A'}</b><strong>${pct(x)}</strong></div><div class="simdesc">Started ${m-s*d===0?'tied':(m-s*d>0?'up ':'down ')+Math.abs(m-s*d)} · Elo ${signed(s*g)} · <span>95% range ${pct(lo)}–${pct(hi)}</span></div>${band(x,lo,hi,col)}`;
 });
 const dif=out[0]-out[1],[lo,hi]=interval(draws[0].map((v,i)=>v-draws[1][i]));
 html+=axis+`<div class="gap"><b>A minus B &nbsp; ${signed(dif*100,2)} percentage points</b><span>95% interval &nbsp; ${signed(lo*100,2)} to ${signed(hi*100,2)} points</span><span>${lo===hi?'These scenarios are identical.':lo<=0&&hi>=0?'The range includes zero. Either team could have the edge.':(lo>0?'A':'B')+' has the higher estimate across this interval.'}</span></div>`;
 $('#sim').innerHTML=html;
}
$$('.sliders input,.sliders select').forEach(el=>el.oninput=()=>{select(null,'[data-set]');simulate()});
$$('[data-set]').forEach(b=>b.onclick=()=>{
 const [m,d,g]=({path:[3,6,0],elo:[3,0,100],both:[3,6,-100]})[b.dataset.set];
 $('#lead').value=m;$('#run').value=d;$('#rating').value=g;$('#venue').value=0;
 select(b,'[data-set]');simulate()
});
const test=STUDY.models.test;
function gainChart(){
 const w=measure('#gain'),x=v=>10+(w-22)*(v+.001)/.007,h=215;
 let a='';
 for(let k=-1;k<=6;k++){
   if(w<400&&k%2)continue;
   for(const mid of [48,134])a+=line(x(k/1000),mid-14,x(k/1000),mid+12,k===0?'#586e65':'#d9deda');
   a+=txt(x(k/1000),207,k===0?'0':signed(k/1000,3).replace('0.','.'),k===6?'end':k===-1?'start':'middle');
 }
 ['strength','path'].forEach((kind,i)=>{
   const y=48+i*86,[mean,lo,hi]=test.brier_gain[kind],c=i?rust:green;
   a+=txt(0,y-27,i?'Then add recent scoring':'Add pregame Elo','start',ink,'marker');
   a+=txt(w,y-27,signed(mean,6),'end',c,'marker');
   a+=line(x(lo),y,x(hi),y,c,4)+dot(x(mean),y,6,c);
   for(const j of [lo,hi])a+=line(x(j),y-7,x(j),y+7,c,2);
   a+=txt(0,y+23,'95% interval   '+signed(lo,6)+' to '+signed(hi,6),'start','#455b53');
 });
 $('#gain').innerHTML=svg(w,h,'Adding Elo improves Brier score by 0.004132. Adding movement improves it by 0.000001 with an interval that crosses zero.',a);
}
function calibration(){
 const w=measure('#cal'),h=Math.min(390,w*.93),x=v=>43+(w-63)*v,y=v=>h-50-(h-90)*v;
 let a=txt(0,14,'Observed home win rate','start',ink,'marker');
 for(let k=0;k<=4;k++){
   const p=k/4;
   a+=line(x(0),y(p),x(1),y(p),'#cbd3cd')+txt(36,y(p)+4,pct(p,0),'end')+txt(x(p),y(0)+21,pct(p,0),'middle');
 }
 a+=line(x(0),y(0),x(1),y(1),'#637c71',1.5,'stroke-dasharray="4 5"');
 a+=txt((x(0)+x(1))/2,h-2,'Predicted home win probability','middle');
 for(const r of STUDY.calibration){
   const X=x(r.forecast),Y=y(r.actual);
   a+='<g><title>'+pct(r.forecast)+' predicted, '+pct(r.actual)+' actual, n = '+r.games+'</title>'+line(X,y(r.lo),X,y(r.hi),green,2)+dot(X,Y,4.4,green)+'</g>';
 }
 $('#cal').innerHTML=svg(w,h,'Actual outcomes broadly track forecasts, with overprediction in the 50 to 60 percent band.',a);
 $('#metricTable').innerHTML='<table><thead><tr><th>Inputs added</th><th>Brier</th><th>Log loss</th></tr></thead><tbody>'+['score','strength','path'].map((k,i)=>'<tr><td>'+['Margin, venue','+ Elo','+ Net change'][i]+'</td><td>'+test.metrics[k].brier.toFixed(6)+'</td><td>'+test.metrics[k].log_loss.toFixed(6)+'</td></tr>').join('')+'</tbody></table>';
}
$('#audit').ontoggle=()=>{if($('#audit').open)calibration()};
const options=x=>x.map(s=>'<option>'+s+'</option>').join('');
$('#school').innerHTML=options(Object.keys(STUDY.schools));$('#school').value='Illinois';
$('#season').innerHTML=options(['All seasons',2026,2025,2024,2023,2022,2021,2020]);
function teams(){
 const key=$('#school').value,year=$('#season').value,rows=STUDY.schools[key][year];
 const [n,k]=rows[0];
 $('#teamSummary').textContent=n===0?'No qualifying leads in this selection.':num(k)+' wins in '+num(n)+' game'+(n===1?'':'s')+' with a lead of 1–10 points.'+(n<15?' This is a small sample.':'');
 $('#teamChart').innerHTML=rows.slice(1).map(([n,k,l,h],i)=>{
   const rate=n>=5?pct(k/n):'';
   return '<div class="group"><div class="rowtop"><span>'+['1–3','4–6','7–10'][i]+' points</span><small>'+num(k)+' of '+num(n)+'</small><b>'+rate+'</b></div>'+(n>=5?band(k/n,l,h,green)+'<div class="tinydata">95% interval · '+pct(l)+' to '+pct(h)+'</div>':'<div class="tinydata">'+(n?'Small sample':'No qualifying games')+'</div>')+'</div>';
 }).join('')+(rows.slice(1).some(r=>r[0]>=5)?axis:'');
}
$('#season').onchange=teams;$('#school').onchange=teams;
function draw(){pathChart();split(sorting);gainChart();if($('#audit').open)calibration();scrollScene()}
simulate();teams();draw();document.fonts.ready.then(draw);
let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(draw,90)});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
