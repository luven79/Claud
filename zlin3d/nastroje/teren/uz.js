(()=>{const o=[];GPS.forEach((P,q)=>{if(P.nx===11||P.nx===6)if(P.x1-P.x0===10)o.push([P.x0,P.z0,P.nx,[...P.h].map(v=>Math.round(v*100))])});return JSON.stringify(o)})()
