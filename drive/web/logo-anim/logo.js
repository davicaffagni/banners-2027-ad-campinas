function logoGlobo(host,src,coef){
  // Logo AD Campinas animada: metade esquerda gira no eixo (meridianos correm para trás), trigo balança.
  const NS='http://www.w3.org/2000/svg',S=335,uid='lg'+Math.random().toString(36).slice(2,7);
  host.innerHTML='<svg viewBox="0 0 700 632" xmlns="'+NS+'" role="img" aria-label="AD Campinas">'
   +'<defs><mask id="'+uid+'" maskUnits="userSpaceOnUse" x="0" y="0" width="700" height="632"><image href="'+src.disco+'" width="700" height="632"/>'
   +'<g class="lg-trigo"><image href="'+src.trigo+'" width="700" height="632"/></g></mask></defs>'
   +'<image href="'+src.aneis+'" width="700" height="632"/><g class="lg-mer" fill="none" stroke="#7b3a04" stroke-width="11" stroke-linecap="round"><path/><path/></g>'
   +'<rect width="700" height="632" fill="#7b3a04" mask="url(#'+uid+')"/></svg>';
  const P=[...host.querySelectorAll('.lg-mer path')];
  const X=y=>coef.reduce((a,k)=>a*y+k,0);
  const rows=[];for(let y=0;y<=632;y+=6){const x=X(y);if(x<S-1)rows.push([y,x]);}
  const desenha=deg=>P.forEach((p,k)=>{const t=((deg+k*45)%90+90)%90,s=Math.sin(t*Math.PI/180);
    p.setAttribute('d','M'+rows.map(([y,x])=>(S-s*(S-x)).toFixed(1)+' '+y).join('L'));p.style.opacity=Math.min(1,t/10,(90-t)/6);});
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){desenha(28);return;}
  const t0=performance.now(),loop=n=>{if(!host.isConnected)return;desenha((n-t0)/1000*12);requestAnimationFrame(loop);};requestAnimationFrame(loop);
}