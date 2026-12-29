(()=>{const o=[];for(const [r,w] of riverWide())o.push({n:r[0].length,s:w.s,P:w.P.map(p=>p.map(v=>+v.toFixed(2))),a:w.a.map(v=>+v.toFixed(2)),bb:w.bb});return JSON.stringify(o)})()
