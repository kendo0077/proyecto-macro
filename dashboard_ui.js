/* Interfaz y gráficos SVG. Sin dependencias ni conexión a internet. */
const rows=buildData(DATA);
const $=id=>document.getElementById(id);
const fmt=(v,d=4)=>Number(v).toLocaleString('es-MX',{minimumFractionDigits:d,maximumFractionDigits:d});
const signed=(v,d=4)=>`${v>=0?'+':'−'}${fmt(Math.abs(v),d)}`;
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#039;');
const state={start:'2020-01',end:'2025-12',lag:0,exclude:false,method:'classic'};
const months=rows.slice(1).map(r=>r.fecha);
for(let id of ['start','end']){
  $(id).innerHTML=months.map(d=>`<option value="${d}">${d}</option>`).join('');
  $(id).value=state[id];
  $(id).addEventListener('change',()=>{state[id]=$(id).value; render();});
}
$('lag').addEventListener('change',()=>{state.lag=Number($('lag').value); render()});
$('exclude').addEventListener('change',()=>{state.exclude=$('exclude').checked; render()});
$('method').addEventListener('change',()=>{state.method=$('method').value; render()});
$('reset').addEventListener('click',()=>{Object.assign(state,{start:'2020-01',end:'2025-12',lag:0,exclude:false,method:'classic'});
  for(let k of ['start','end','lag','exclude','method'])$(k)[k==='exclude'?'checked':'value']=state[k];render();});
$('scenario').addEventListener('input',()=>{const s=Number($('scenario').value);$('scenarioValue').textContent=signed(s,1)+'%';
 if(window.currentModel)$('scenarioOutput').textContent=fmt(window.currentModel.a+window.currentModel.b*s,3)+'%';});

function range(xs){let a=Math.min(...xs),b=Math.max(...xs);if(!(a<b)){a-=1;b+=1;}const pad=(b-a)*.11;return [a-pad,b+pad];}
function svgFrame(W,H){return {W,H,L:67,R:21,T:25,B:62,PW:W-88,PH:H-87};}
function chartBase(W,H,xmin,xmax,ymin,ymax,xlabel,ylabel,xTickLabels=null){
  const g=svgFrame(W,H),xx=v=>g.L+(v-xmin)/(xmax-xmin)*g.PW,yy=v=>g.T+g.PH-(v-ymin)/(ymax-ymin)*g.PH;
  let s=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(ylabel)} en función de ${esc(xlabel)}" style="width:100%;height:auto;overflow:visible">`;
  for(let k=0;k<=4;k++){const v=ymin+k*(ymax-ymin)/4,y=yy(v);s+=`<line x1="${g.L}" y1="${y}" x2="${W-g.R}" y2="${y}" stroke="#e6edf0"/><text x="${g.L-9}" y="${y+4}" font-size="10" text-anchor="end" fill="#667e8a">${fmt(v,1)}</text>`;}
  for(let k=0;k<=4;k++){const v=xmin+k*(xmax-xmin)/4,x=xx(v);s+=`<line x1="${x}" y1="${g.T}" x2="${x}" y2="${g.T+g.PH}" stroke="#f3f6f8"/><text x="${x}" y="${H-g.B+21}" font-size="10" text-anchor="middle" fill="#667e8a">${xTickLabels?esc(xTickLabels[k]):fmt(v,1)}</text>`;}
  s+=`<text x="${(g.L+W-g.R)/2}" y="${H-9}" text-anchor="middle" font-size="12" fill="#426178">${esc(xlabel)}</text>`;
  s+=`<text transform="translate(15 ${g.T+g.PH/2}) rotate(-90)" text-anchor="middle" font-size="12" fill="#426178">${esc(ylabel)}</text>`;
  return {g,xx,yy,s};
}
function scatterSvg(m){
  const x=m.rows.map(r=>r.xmodel),y=m.rows.map(r=>r.y);const [xmin,xmax]=range(x),[ymin,ymax]=range(y);
  const z=chartBase(680,350,xmin,xmax,ymin,ymax,state.lag?`FIX con rezago de ${state.lag} mes(es) (%)`:'Variación mensual FIX (%)','Inflación mensual (%)');
  let s=z.s;
  const yA=m.a+m.b*xmin,yB=m.a+m.b*xmax;
  s+=`<line x1="${z.xx(xmin)}" y1="${z.yy(yA)}" x2="${z.xx(xmax)}" y2="${z.yy(yB)}" stroke="#d2a05d" stroke-width="3"/>`;
  m.rows.forEach((r,i)=>{const special=['2020-03','2020-04'].includes(r.fecha),radii=special?6:4;
   s+=`<circle cx="${z.xx(r.xmodel)}" cy="${z.yy(r.y)}" r="${radii}" fill="${special?'#d36a72':'#0b837c'}" stroke="white" stroke-width="1" opacity=".87"><title>${r.fecha}: FIX ${signed(r.xmodel,2)}%, inflación ${signed(r.y,2)}%</title></circle>`;
   if(special&&state.lag===0)s+=`<text x="${z.xx(r.xmodel)-5}" y="${z.yy(r.y)-12}" font-size="10" text-anchor="end" fill="#c25f68">${r.fecha}</text>`;
  });
  return s+'</svg>';
}
function plotSeries(dataset,key,label,col){
  const W=640,H=250;let ys=dataset.map(r=>r[key]);const [lo,hi]=range([...ys,0]);
  const z=chartBase(W,H,0,Math.max(1,dataset.length-1),lo,hi,'Mes',label,Array.from({length:5},(_,k)=>dataset[Math.round(k*(dataset.length-1)/4)].fecha));
  let s=z.s;
  const pts=ys.map((v,i)=>`${z.xx(i)},${z.yy(v)}`).join(' ');
  const zero=z.yy(0);s+=`<line x1="${z.g.L}" x2="${W-z.g.R}" y1="${zero}" y2="${zero}" stroke="#9bb2be" stroke-width="1.4" stroke-dasharray="4 3"/>`;
  s+=`<polyline points="${pts}" stroke="${col}" fill="none" stroke-width="2.6" stroke-linejoin="round"/>`;
  dataset.forEach((r,i)=>s+=`<circle cx="${z.xx(i)}" cy="${z.yy(r[key])}" r="2.5" fill="${col}"><title>${r.fecha}: ${signed(r[key],2)}%</title></circle>`);
  return s+'</svg>';
}
function residualSvg(m){
  const W=680,H=230,ys=m.resid;const maxabs=Math.max(.1,...ys.map(v=>Math.abs(v)))*1.15;
  const z=chartBase(W,H,0,Math.max(1,m.n-1),-maxabs,maxabs,'Mes','Error estimado (pp)',Array.from({length:5},(_,k)=>m.rows[Math.round(k*(m.n-1)/4)].fecha));
  let s=z.s;
  const width=Math.max(2,(z.g.PW/m.n)*.75);
  m.resid.forEach((v,i)=>{const y0=z.yy(0),yv=z.yy(v);
    s+=`<rect x="${z.xx(i)-width/2}" y="${Math.min(y0,yv)}" width="${width}" height="${Math.max(.8,Math.abs(y0-yv))}" fill="${v<0?'#d36a72':'#0b837c'}" opacity=".8"><title>${m.rows[i].fecha}: residuo ${signed(v,3)} pp</title></rect>`;
  });return s+'</svg>';
}
function setNote(text){$('note').textContent=text;}
function render(){
  if(state.start>state.end){setNote('La fecha inicial no puede ser posterior a la final.');return;}
  let d=selectData(rows,state.start,state.end,state.lag,state.exclude),m;
  try{m=regression(d,state.method);}catch(e){setNote(e.message);return;}
  window.currentModel=m;
  $('loading').hidden=true;
  $('content').hidden=false;
  setNote(`Muestra: ${state.start} a ${state.end} · ${m.n} observaciones útiles · rezago X = ${state.lag} · método ${$('method').selectedOptions[0].text}.`);
  $('metricSlope').textContent=signed(m.b);$('metricR2').textContent=fmt(m.r2);$('metricP').textContent=fmt(m.p_b);$('metricN').textContent=m.n;
  $('eq').textContent=`Ŷ = ${fmt(m.a)} ${m.b>=0?'+':'−'} ${fmt(Math.abs(m.b))} × X`;
  $('eval').textContent=`Por cada aumento de 1% en la variación del FIX, la inflación mensual estimada cambia ${signed(m.b)} puntos porcentuales. El modelo explica ${fmt(100*m.r2,2)}% de la variabilidad observada. Es una asociación, no una prueba causal.`;
  $('scatter').innerHTML=scatterSvg(m);
  $('lineX').innerHTML=plotSeries(m.rows,'x','Variación FIX (%)','#0b837c');
  $('lineY').innerHTML=plotSeries(m.rows,'y','Inflación mensual (%)','#d36a72');
  $('residual').innerHTML=residualSvg(m);
  $('significance').innerHTML=m.p_b<.05?`<span class="status okay">p &lt; 0.05 según ${esc($('method').selectedOptions[0].text)}; se rechaza b = 0.</span>`:
    `<span class="status soft">p ≥ 0.05 según ${esc($('method').selectedOptions[0].text)}; no se rechaza b = 0.</span>`;
  $('coef').innerHTML=`<tr><td>Constante (a)</td><td>${fmt(m.a,5)}</td><td>${fmt(m.se_a,5)}</td><td>${fmt(m.t_a,3)}</td><td>${fmt(m.p_a,5)}</td></tr>
    <tr><td>Pendiente (b)</td><td>${fmt(m.b,5)}</td><td>${fmt(m.se_b,5)}</td><td>${fmt(m.t_b,3)}</td><td>${fmt(m.p_b,5)}</td></tr>`;
  $('scenarioOutput').textContent=fmt(m.a+m.b*Number($('scenario').value),3)+'%';
  $('scenarioValue').textContent=signed(Number($('scenario').value),1)+'%';
  let full=regression(selectData(rows,state.start,state.end,state.lag,false),state.method);
  let reduced=regression(selectData(rows,state.start,state.end,state.lag,true),state.method);
  $('sensitivity').innerHTML=`<tr><td>Muestra completa</td><td>${full.n}</td><td>${signed(full.b)}</td><td>${fmt(full.r2)}</td><td>${fmt(full.p_b)}</td></tr><tr><td>Sin marzo/abril 2020</td><td>${reduced.n}</td><td>${signed(reduced.b)}</td><td>${fmt(reduced.r2)}</td><td>${fmt(reduced.p_b)}</td></tr>`;
  const show=d.slice(0,12);$('rawTable').innerHTML=show.map(r=>`<tr><td>${r.fecha}</td><td>${fmt(r.fix,4)}</td><td>${fmt(r.inpc,3)}</td><td>${signed(r.x,3)}</td><td>${signed(r.y,3)}</td></tr>`).join('');
  $('dataMore').textContent=`Mostrando 12 de ${d.length} filas; descarga el CSV para consultar todas.`;
  $('smallWarning').hidden=m.n>=40;
}
function downloadFile(filename,content,type){const blob=new Blob([content],{type}),url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('download').addEventListener('click',()=>{
 const dat=selectData(rows,state.start,state.end,state.lag,state.exclude),m=regression(dat,state.method);
 let csv='fecha,FIX_promedio_mensual,INPC_general,X_variacion_FIX_pct,Y_inflacion_mensual_pct,X_modelo_pct,Y_ajustada_pct,residuo_pp\n';
 dat.forEach((r,i)=>csv+=`${r.fecha},${r.fix},${r.inpc},${r.x},${r.y},${r.xmodel},${m.fitted[i]},${m.resid[i]}\n`);
 downloadFile('Macrolab_Datos_y_Regresion.csv','\ufeff'+csv,'text/csv;charset=utf-8');
});
$('downloadSummary').addEventListener('click',()=>{
 const m=window.currentModel;
 const txt=`MACROLAB — FIX E INPC (MÉXICO)\nMuestra: ${state.start} a ${state.end}; n=${m.n}; rezago X=${state.lag}; método=${state.method}\nEcuación: Y = ${m.a.toFixed(6)} + (${m.b.toFixed(6)}) X\nR²=${m.r2.toFixed(6)}\nSE(b)=${m.se_b.toFixed(6)}\nt(b)=${m.t_b.toFixed(5)}\np(b)=${m.p_b.toFixed(7)}\n\nResultados descriptivos, no causales.\nBase compilada para proyecto Macro II; pendiente cotejo oficial directo FIX 2024-2025.\nFuentes: https://www.inegi.org.mx/temas/inpc/ ; https://www.banxico.org.mx/SieInternet/\n`;
 downloadFile('MacroLab_Informe.txt',txt,'text/plain;charset=utf-8');
});
render();
