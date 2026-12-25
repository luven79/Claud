import json,subprocess,math
KX=111320*math.cos(math.radians(49.2263));KY=110540
def h(n,x,z,R):
    b=[17.6670+(x-R)/KX,49.2263-(z+R)/KY,17.6670+(x+R)/KX,49.2263-(z-R)/KY];b=','.join('%.5f'%v for v in b)
    for s in('https://api.panoramax.xyz/api/search','https://panoramax.openstreetmap.fr/api/search','https://panoramax.mapcomplete.org/api/search'):
        o=subprocess.run(['curl','-sL','-m','40',f'{s}?bbox={b}&limit=500'],capture_output=True,text=True).stdout
        try:F=json.loads(o).get('features',[])
        except Exception:print(n,s,'chyba',o[:100]);continue
        L=[]
        for f in F:
            X=(f['geometry']['coordinates'][0]-17.6670)*KX;Z=-(f['geometry']['coordinates'][1]-49.2263)*KY;L.append((round(math.hypot(X-x,Z-z)),round(X),round(Z),f['properties'].get('view:azimuth'),f['properties'].get('datetime','')[:10],f['id']))
        L.sort(key=lambda t:t[0]);print(n,s.split('/')[2],len(L),L[:6])
h('Podlesi',606,-1292,350);h('prehrada',1755,-4195,400)
