# r68: osy i pro cyklostezky
def _r89(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:60]);s=s.replace(a,b)
_r89("const ok=r=>r&&/foot|path|steps","const ok=r=>r&&/foot|cycle|path|steps")
_r89("Math.hypot(r[3][0]-x,r[3][1]-z)<1.2;if(!ok(r))","Math.hypot(r[3][0]-x,r[3][1]-z)<3.2;if(!ok(r))")
