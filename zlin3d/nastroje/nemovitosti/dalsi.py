"""Nabídky Euro Reality Zlín, BEN Reality a Machala Reality -> přidá do zlin3d/zlin_nemovitosti.json (za nabídky Zvonku).
python3 -I dalsi.py PRACOVNI_SLOZKA stahni|zpracuj [datum]      (spouštět až po zvonek.py; opakované spuštění své nabídky nahradí)
Ukládají se jen údaje (druh, cena, dispozice, plocha, adresa z inzerátu, odkaz): žádné fotky, texty ani jména makléřů. Jedna stránka za sekundu.
Dům se rozsvítí jen tehdy, když inzerát sám uvádí číslo a RÚIAN ho na té ulici zná (půdorys z RÚIAN, střecha z laseru DMP). Jinak ulice, jinak jen seznam."""
import sys,os,re,json,html,math,time,subprocess,collections,datetime,io,unicodedata,urllib.parse
import numpy as np
from PIL import Image,ImageDraw
S,co=sys.argv[1],sys.argv[2];J=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../zlin_nemovitosti.json')
KX=111320*math.cos(math.radians(49.2263));KY=110540;xz=lambda lo,la:((lo-17.6670)*KX,-(la-49.2263)*KY)
AG=[{'n':'Euro Reality Zlín','w':'https://www.eurorealityzlin.cz'},{'n':'BEN Reality','w':'https://www.benreality.cz'},{'n':'Machala Reality','w':'https://machalareality.cz'}]
def curl(u,p):subprocess.run(['curl','-sSL','-f','-m','40',u,'-o',p],check=False)
def get(k,l,f):
    p=os.path.join(S,f)
    if not os.path.exists(p) or os.path.getsize(p)<2000:curl(AG[k]['w']+l,p);time.sleep(1)
    return open(p,errors='replace').read() if os.path.exists(p) else ''
def T(t):return re.sub(r'\s+',' ',re.sub(r'[\s|]*\|[\s|]*','|',html.unescape(re.sub(r'<[^>]+>','|',re.sub(r'(?s)<(script|style|svg|noscript).*?</\1>','',t)))).replace('\xa0',' '))
def cislo(s):m=re.search(r'\d[\d .]*',s or '');return int(re.sub(r'\D','',m.group(0))) if m else 0
ven=collections.Counter();N=[]   # (agentura, pronájem, název, adresa, cena, plocha, odkaz)
def er():
    for r in(0,1):
        for l in sorted(set(re.findall(r'/cs/nemovitost/\d+-[^"?#]+',get(0,f'/cs/nabidka-nemovitosti?offer_id={r+1}',f'er_{r+1}.html')))):
            q=T(get(0,l,'er_d'+re.search(r'\d+',l).group(0)+'.html'));e=q.find('|Nezávazná poptávka|');i=q.rfind('|Nabídka nemovitostí|',0,e);P=q[i+21:e].split('|')
            if i<0 or len(P)<2:ven['bez údajů']+=1;continue
            if re.search(r'(?i)hledáme ke koupi',P[0]):ven['poptávka']+=1;continue
            b=[p for p in P[2:] if re.match(r'(?i)rezervace|pronajato|prodáno|připravujeme',p)]
            if b:ven[b[0].split()[0].lower()]+=1;continue
            c=next((p for p in P[2:] if re.search(r'\d Kč$',p)),'');pl=next((P[k+1] for k,p in enumerate(P[:-1]) if re.search(r'(Obytná|Užitná) plocha:$',p)),'');N.append((0,r,P[0],P[1],cislo(c),cislo(pl),l))
def ben():
    n=1;k=1;vid=set()
    while k<=n:
        t=get(1,'/reality/'+(f'page-{k}' if k>1 else ''),f'br_sezn{k if k>1 else ""}.html');n=max([n]+[int(v) for v in re.findall(r'/reality/page-(\d+)',t)]);k+=1
        for m in re.finditer(r'(?s)<li class="list-items__item">(.*?)</li>',t):
            s=m.group(1);g=lambda c:T(re.search(r'(?s)class="list-items__item__'+c+r'"[^>]*>(.*?)</(?:p|h4)>',s).group(1)).strip(' |');c,nz,ad=g('title'),g('price'),g('info');l=re.search(r'data-href="([^"]+)',s).group(1)
            if l in vid:continue
            vid.add(l)
            if re.search(r'(?i)rezerv|prod[aá]no|pronajato',T(s)):ven['rezervace']+=1;continue
            u=re.search(r'/(\d{10})_',re.search(r'<img src="([^"]+)',s).group(1))   # obrázek starší než rok = nejspíš zapomenutý inzerát (stav stránka neuvádí)
            if not u or time.time()-int(u.group(1))>365*86400:ven['starší než rok']+=1;continue
            N.append((1,int('měs' in c or bool(re.search('(?i)pronájem',nz))),nz,ad,cislo(c),0,l))
def mach():
    for l in sorted(set(re.findall(r'/nemovitosti/[a-z0-9-]+-\d+/',get(2,'/nemovitosti/','mr_sezn.html')))):
        q=T(get(2,l,'mr_d'+re.search(r'(\d+)/$',l).group(1)+'.html'));i=q.find('|Napište mi:');P=q[:i].split('|') if i>0 else []
        k=next((k for k,p in enumerate(P) if re.fullmatch(r'[\d ]+,-',p)),0);op=re.search(r'\|Operace\|([^|]+)',q)
        if not k or not op:ven['bez údajů']+=1;continue
        if re.search(r'(?i)rezervováno|prodáno\b|pronajato\b',' '.join(P[-12:])):ven['rezervace']+=1;continue
        pl=re.search(r'\|Plocha (?:podlahová|užitná)\|(\d+)',q);N.append((2,int('ron' in op.group(1)),P[k-2],P[k-1],cislo(P[k]),int(pl.group(1)) if pl else 0,l))
er();ben();mach();print('nabídek',len(N),'vyřazeno',dict(ven))
if co=='stahni':sys.exit()
R='https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/'
def ruian(v,w,g='false'):
    f=os.path.join(S,f'ruian{v}_'+re.sub(r'\W+','_',unicodedata.normalize('NFKD',f'{v}_{w}_{g}'))+'.json')
    if not os.path.exists(f):curl(R+f'{v}/query?'+urllib.parse.urlencode({'where':w,'outFields':'*','returnGeometry':g,'outSR':4326,'f':'json'}),f)
    return json.load(open(f)).get('features',[])
nor=lambda s:re.sub(r'\s+',' ',s.lower().replace('tř.','třída')).strip()
def dum(ul,ev,cd,psc):
    K=[a['attributes'] for a in ruian(1,f'cislodomovni={cd} AND '+(f'psc={psc}' if psc else 'psc>=76001 AND psc<=76399'))];K=[a for a in K if ('č.ev.' in a['adresa'])==ev and (nor(a['adresa']).startswith(nor(ul)+' ') or ev and nor(ul) in nor(a['adresa']))]
    if len(K)!=1 or not K[0]['stavebniobjekt']:return None
    g=ruian(3,f"kod={K[0]['stavebniobjekt']}",'true')
    if not g or 'geometry' not in g[0]:return None
    r=max(g[0]['geometry']['rings'],key=len)[:-1];return K[0]['adresa'],[xz(*p) for p in r],r
def strecha(r):   # výška střechy v modelu: horní čtvrtina laserového povrchu v půdorysu (laser je posunutý o 0,75 m na západ a 0,35 m na jih)
    L=[p[0] for p in r];B=[p[1] for p in r];m=3e-5;b=(min(L)-m,min(B)-m,max(L)+m,max(B)+m);n=128;f=os.path.join(S,'dmp_%.6f_%.6f.tif'%b[:2])
    if not os.path.exists(f):curl('https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp/ImageServer/exportImage?bbox='+','.join('%.8f'%v for v in b)+f'&bboxSR=4326&imageSR=4326&size={n},{n}&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image',f)
    A=np.array(Image.open(f),float);M=Image.new('L',(n,n));ImageDraw.Draw(M).polygon([((x-.75/KX-b[0])/(b[2]-b[0])*n,(b[3]-(y-.35/KY))/(b[3]-b[1])*n) for x,y in r],fill=1);v=A[(np.array(M)>0)&(A>150)&(A<700)]
    return round(float(np.percentile(v,75))-224.4413,1) if len(v) else 0
def ulice(ul):
    o=[]
    for g in ruian(4,"nazev='"+ul.replace("'","''")+"' AND obec=585068",'true'):
        p=[xz(*q) for l in g['geometry']['paths'] for q in l];q=p[len(p)//2]
        if -7260<q[0]<4000 and -6800<q[1]<3200:o.append((math.hypot(*q),q,g['attributes']['nazev']))
    return min(o)[1:] if o else None
O=[];mimo=collections.Counter()
for ag,r,nz,ad,c,pl,l in N:
    a=re.sub(r',?\s*\d{3} ?\d{2}\b.*$','',ad);p=re.search(r'\b(\d{3}) ?(\d{2})\b(?! ?\d)',ad[len(a):]);psc=int(p.group(1)+p.group(2)) if p else 0;a=re.sub(r'(?i),\s*(zlín( \d+)?|louky).*$','',a) if ag!=2 else a
    if ag==2:q=ad.split(', ');psc={'Fryšták':76316,'Zlín':0}.get(q[0],99999);a=' '.join(q[1:])
    if re.match(r'^\d+ \d+, ',a):a=a.split(', ',1)[1]                    # „parcela, ulice“
    m=re.match(r'^(.*?)\s*(č\.ev\.|č\.p\.)?\s*(\d+)$',a);ul,cd,ev=(m.group(1).strip(' ,'),int(m.group(3)),m.group(2)=='č.ev.') if m else (a.strip(' ,'),0,False)
    s=nor(nz);ds=re.search(r'\b(\d)\s?\+\s?(kk|\d)\b',s);ds=ds.group(1)+'+'+ds.group(2) if ds else '';pz=bool(re.search('pozem',s)) and not re.search('chat|dům',s)
    if not pl:q=re.search(r'(\d[\d ]*) ?m(?:2|²|\))',s);pl=cislo(q.group(1)) if q else 0
    if re.search('garáž zl|^prodej garáž|parkovací',s):k,n=2,'Garáž / stání'
    elif pz:k,n=2,'Pozemek'
    elif 'chat' in s:k,n=2,'Chata'
    elif re.search('kancelář|komerč|sklad|polyfunk|budov',s):k,n=2,'Komerční prostor'
    elif 'čtvrtdom' in s:k,n=1,'Čtvrtdomek'
    elif re.search('půldom|1/2 dom',s):k,n=1,'Půldomek'
    elif re.search(r'byt|^\d\s?\+',s) and not re.search('rodinný dům',s):k,n=0,'Byt'
    elif re.search('dům|dom',s):k,n=1,'Rodinný dům'
    else:k,n=2,'Nemovitost'
    if k==2:ds=''
    H=0;b=0;d=dum(ul,ev,cd,psc) if cd and not pz else None
    if d:
        x=sum(q[0] for q in d[1])/len(d[1]);z=sum(q[1] for q in d[1])/len(d[1]);u=d[0].split(', ')[0];u=u if not u.startswith('č.ev.') else d[0].split(', ')[1]+' '+u
        if not(-7260<x<4000 and -6800<z<3200):mimo[ad]+=1;continue
        b=2;H=[[strecha(d[2]),[round(v,1) for q in d[1] for v in q]]];X,Y=round(x),round(z)
    else:
        w=None if re.search('Podvesná VI, ',nz) and ul=='Podvesná VII' else ulice({'Svatopluka Čecha':'Svat. Čecha'}.get(ul,ul)) if psc in(0,76001,76005,76302) else None
        if w:(x,z),u=w;X,Y=round(x),round(z)
        elif re.search('Podvesná',ul):X=Y=0;b=1;u='Podvesná'               # název a adresa inzerátu si odporují (VI / VII)
        elif re.search('Malenovic',ad+nz) and 'Zlín' in ad+nz:X=Y=0;b=1;u='Malenovice'
        elif re.search('Štákovy',ad+nz):X=Y=0;b=1;u='Štákovy Paseky'
        elif 'Hostišov' in nz:X=Y=0;b=1;u='Hostišová'
        elif 'Žabárna' in nz:X=Y=0;b=1;u='Fryšták, Žabárna'
        else:mimo[ad]+=1;continue
    O.append([X,Y,r,k,n,ds,str(pl) if pl else '',u,c,l,b,0,'',H,ag+1])
D=json.load(open(J));assert D.get('z')!=0,'nemovitosti jsou vypnuté – nejdřív prepnout.py zap'
dt=sys.argv[3] if len(sys.argv)>3 else time.strftime('%-d. %-m. %Y');D['a']=[{**a,'d':dt} for a in AG];D['o']=[o for o in D['o'] if len(o)<15]+O
json.dump(D,open(J,'w'),ensure_ascii=False,separators=(',',':'))
print('mimo model / bez polohy',dict(mimo));print('přidáno',len(O),collections.Counter(o[14] for o in O),'celkem',len(D['o']))
for o in O:print(*o[:13],[(h[0],len(h[1])//2) for h in o[13]] if o[13] else '-',o[14],sep=' | ')
