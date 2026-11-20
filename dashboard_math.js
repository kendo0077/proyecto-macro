/* MacroLab — cálculos de mínimos cuadrados para dashboard autónomo.
   Este módulo no depende de bibliotecas externas. */
function gammaLog(z){
  const p=[0.99999999999980993,676.5203681218851,-1259.1392167224028,771.3234287776531,-176.6150291621406,12.507343278686905,-0.13857109526572012,9.9843695780195716e-6,1.5056327351493116e-7];
  if(z<0.5)return Math.log(Math.PI)-Math.log(Math.sin(Math.PI*z))-gammaLog(1-z);
  z-=1;let x=p[0];for(let i=1;i<9;i++)x+=p[i]/(z+i);
  let t=z+7.5;return 0.5*Math.log(2*Math.PI)+(z+.5)*Math.log(t)-t+Math.log(x);
}
function betaFrac(a,b,x){
  const FPMIN=1e-30,EPS=3e-14,MAX=250;
  let qab=a+b,qap=a+1,qam=a-1,c=1,d=1-qab*x/qap;
  if(Math.abs(d)<FPMIN)d=FPMIN;d=1/d;let h=d;
  for(let m=1;m<=MAX;m++){
    let m2=2*m;
    let aa=m*(b-m)*x/((qam+m2)*(a+m2));
    d=1+aa*d;if(Math.abs(d)<FPMIN)d=FPMIN;c=1+aa/c;if(Math.abs(c)<FPMIN)c=FPMIN;
    d=1/d;h*=d*c;
    aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2));
    d=1+aa*d;if(Math.abs(d)<FPMIN)d=FPMIN;c=1+aa/c;if(Math.abs(c)<FPMIN)c=FPMIN;
    d=1/d;let del=d*c;h*=del;if(Math.abs(del-1)<EPS)break;
  }
  return h;
}
function betaRegular(a,b,x){
  if(x<=0)return 0;if(x>=1)return 1;
  const bt=Math.exp(gammaLog(a+b)-gammaLog(a)-gammaLog(b)+a*Math.log(x)+b*Math.log1p(-x));
  if(x<(a+1)/(a+b+2))return bt*betaFrac(a,b,x)/a;
  return 1-bt*betaFrac(b,a,1-x)/b;
}
function pvalueT(t,df){
  if(!Number.isFinite(t))return 0;
  if(df<=0)return NaN;
  return Math.max(0,Math.min(1,betaRegular(df/2,.5,df/(df+t*t))));
}
function matrix2mul(A,B){return [
  [A[0][0]*B[0][0]+A[0][1]*B[1][0],A[0][0]*B[0][1]+A[0][1]*B[1][1]],
  [A[1][0]*B[0][0]+A[1][1]*B[1][0],A[1][0]*B[0][1]+A[1][1]*B[1][1]]
];}
function buildData(raw){return raw.map((d,i)=>({
  fecha:d.fecha, fix:Number(d.FIX_promedio_mensual),inpc:Number(d.INPC_general),
  x:i?100*(d.FIX_promedio_mensual/raw[i-1].FIX_promedio_mensual-1):NaN,
  y:i?100*(d.INPC_general/raw[i-1].INPC_general-1):NaN
}));}
function selectData(rows,start,end,lag,excl){return rows.map((r,i)=>({...r,xmodel:i>=lag?rows[i-lag].x:NaN})).filter(r=>
  r.fecha>=start&&r.fecha<=end&&!((r.fecha==='2020-03'||r.fecha==='2020-04')&&excl)&&Number.isFinite(r.xmodel)&&Number.isFinite(r.y)
);}
function regression(rows,method='classic'){
  const n=rows.length;
  if(n<4)throw Error('Se necesitan al menos cuatro observaciones.');
  const sx=rows.reduce((z,r)=>z+r.xmodel,0),sy=rows.reduce((z,r)=>z+r.y,0);
  const mx=sx/n,my=sy/n;
  let ssx=0,ssy=0,ssxy=0;
  for(const r of rows){ssx+=(r.xmodel-mx)**2;ssy+=(r.y-my)**2;ssxy+=(r.xmodel-mx)*(r.y-my);}
  if(ssx<1e-13)throw Error('X no presenta suficiente variabilidad.');
  const b=ssxy/ssx,a=my-b*mx;
  let sse=0;const fitted=rows.map(r=>a+b*r.xmodel);
  const resid=rows.map((r,i)=>{const u=r.y-fitted[i];sse+=u*u;return u;});
  const r2=ssy>0?1-sse/ssy:1;
  const det=n*rows.reduce((v,r)=>v+r.xmodel*r.xmodel,0)-sx*sx;
  const inv=[[rows.reduce((v,r)=>v+r.xmodel*r.xmodel,0)/det,-sx/det],[-sx/det,n/det]];
  let cov;
  if(method==='classic')cov=inv.map(row=>row.map(v=>v*sse/(n-2)));
  else{
    let meat=[[0,0],[0,0]];
    function accrue(i,j,weight){const vi=[1,rows[i].xmodel],vj=[1,rows[j].xmodel],u=resid[i]*resid[j]*weight;
      for(let p=0;p<2;p++)for(let q=0;q<2;q++)meat[p][q]+=u*vi[p]*vj[q];}
    if(method==='hc3'){
      for(let i=0;i<n;i++){const h=1/n+(rows[i].xmodel-mx)**2/ssx;accrue(i,i,1/(1-h)**2);}
    } else if(method==='hac2'){
      for(let i=0;i<n;i++)accrue(i,i,1);
      for(let l=1;l<=2;l++){const w=1-l/3;for(let i=l;i<n;i++){accrue(i,i-l,w);accrue(i-l,i,w);}}
    } else throw Error('Método inválido');
    cov=matrix2mul(matrix2mul(inv,meat),inv);
  }
  const sea=Math.sqrt(Math.max(0,cov[0][0])),seb=Math.sqrt(Math.max(0,cov[1][1]));
  const ta=a/sea,tb=b/seb;
  return {a,b,r2,n,se_a:sea,se_b:seb,t_a:ta,t_b:tb,p_a:pvalueT(ta,n-2),p_b:pvalueT(tb,n-2),
    rmse:Math.sqrt(sse/n), fitted,resid, rows, method};
}
