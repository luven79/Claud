# řada šikmo stojících aut ve stínu domů na jižní straně T. Bati (x 298–371), odečteno ze zesvětleného ortofota – JEDNOU
import json
f='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(f));assert len(J['a'])//4==24126,len(J['a'])//4
for x,z,c in [(298.9,87.1,2),(304.2,87.1,1),(314.6,87.4,7),(318.1,87.3,2),(321.7,87.3,7),(338.6,87.7,2),(342.9,87.9,1),(346.3,87.9,2),(350,88,7),(357.7,88.1,0),(360.7,88,2),(364.7,88.1,4),(368.4,88.1,5),(371.3,88.1,7)]:J['a']+=[round(x*10),round(z*10),46,c]
json.dump(J,open(f,'w'),separators=(',',':'));print(len(J['a'])//4)
