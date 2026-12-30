import json,math,subprocess,urllib.parse,numpy as np
KX=111320*math.cos(math.radians(49.2263));KY=110540
def ll(x,z): return 17.6670+x/KX,49.2263-z/KY
a=ll(-7260,3200);b=ll(4000,-6800)
q=dict(geometry=f'{a[0]},{a[1]},{b[0]},{b[1]}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='*',f='json',returnGeometry='true')
r=subprocess.run(['curl','-s','-m','60','https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer/35/query?'+urllib.parse.urlencode(q)],capture_output=True,text=True).stdout
F=json.loads(r);out=[]
Z=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
for f in F.get('features',[]):
    g=f['geometry'];x=(g['x']-17.667)*KX;z=-(g['y']-49.2263)*KY
    near=[(i,b[0],b[2],b[3]) for i,b in enumerate(Z['b']) if min(math.hypot(b[4][0][k]-x,b[4][0][k+1]-z) for k in range(0,len(b[4][0]),2))<16]
    out.append([round(x,1),round(z,1)]);print(round(x),round(z),{k:v for k,v in f['attributes'].items() if v and k not in('objectid','OBJECTID','shape')},near)
json.dump(out,open('cerp/st.json','w'))
