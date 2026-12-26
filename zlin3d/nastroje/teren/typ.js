(()=>{const s=[];for(let k=0;k<GPI.length;k++)s.push(GPI[k]?GPS[GPI[k]-1].nx:0);return GN+'|'+DEM.x0+'|'+DEM.z0+'|'+s.join(',')})()
