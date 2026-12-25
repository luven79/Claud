JSON.stringify(D.r.map((r,i)=>[i,r[0],r[1],r[2]||'',r[3].map(v=>+v.toFixed(2)),r.zv?1:0,r[4]?1:0]))
