"""Nabídka Agentury Zvonek -> zlin3d/zlin_nemovitosti.json.
python3 -I zvonek.py PRACOVNI_SLOZKA stahni|zpracuj [datum]
Ukládají se jen údaje (druh, cena, dispozice, plocha, patro, ulice, odkaz): žádné fotky, texty ani jména makléřů.
Stahuje jednu stránku za sekundu; už stažené stránky znovu nestahuje (pro nové kolo dát prázdnou složku)."""
import sys,os,re,json,html,math,time,subprocess,collections
S,co=sys.argv[1],sys.argv[2];W='https://zvonek.cz';Z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../')
def get(u,f):
    p=os.path.join(S,f)
    if not os.path.exists(p) or os.path.getsize(p)<2000:
        subprocess.run(['curl','-sS','-f','-m','25',W+u,'-o',p],check=False);time.sleep(1)
    return open(p,errors='replace').read() if os.path.exists(p) else ''
KX=111320*math.cos(math.radians(49.2263))
def mapa():
    t=get('/nemovitosti','sezn.html');l=re.search(r'/nemovitosti/\d+-[^"#?]+',t).group(0);t=get(l,'mapa.html')   # mapa v detailu nese všechny nabídky s polohou
    i=t.rfind('[{"id":0',0,t.find('"map_marker_icon"'));V,_=json.JSONDecoder().raw_decode(t[i:]);o=[]
    for v in V:
        if not v.get('latitude'):continue
        x=(float(v['longitude'])-17.6670)*KX;z=-(float(v['latitude'])-49.2263)*110540
        if -7260<x<4000 and -6800<z<3200:o.append((round(x,1),round(z,1),v['title'],v['link']))
    return o
def seznam():
    P={}
    for c in('prodej','pronajem'):
        n=1;k=1
        while k<=n:
            t=get(f'/nemovitosti-podle-kategorie/{c}?paginator-page={k}',f'c_{c}_{k}.html')
            if k==1:n=max([int(v) for v in re.findall(r'paginator-page=(\d+)',t)] or [1])
            for m in re.finditer(r'(?s)<a href="(/nemovitosti/\d+-[^"]+)" class="item[^>]*>(.*?)</a>',t):
                g=re.search(r'(?s)class="name-of-city-listing[^"]*">(.*?)</small>',m.group(2));P[m.group(1)]=html.unescape(g.group(1)).strip() if g else ''
            k+=1
    return P
def detail(l):
    t=get(l,'d_'+re.search(r'/(\d+)-',l).group(1)+'.html');q=html.unescape(re.sub(r'<[^>]+>','|',re.sub(r'(?s)<(script|style).*?</\1>','',t)));q=re.sub(r'[\s|]*\|[\s|]*','|',q)
    i=q.find('|Parametry|');j=q.find('|Zobrazit více',i);L=q[i+11:j if j>0 else i+1500].split('|');K={'Cena','Stav zakázky','Typ nemovitosti','Typ nabídky','Dispozice','Podlaží','Počet podlaží v domě','Celková podlahová plocha','Užitná plocha','Plocha pozemku','Plocha parcely','Poznámka k ceně'};D={}
    for a,b in zip(L,L[1:]):
        if a in K and a not in D and b not in K:D[a]=b
    return D
M=mapa();P=seznam();print('na mapě v modelu',len(M),'v seznamech',len(P))
D={m[3]:detail(m[3]) for m in M}
if co=='stahni':sys.exit()
UL={(x,z):P[l] for x,z,t,l in M if P.get(l) and P[l]!='Zlín'};B=json.load(open(Z+'zlin.json'))['b']
def pudorys(j):return next([round(v,1) for v in b[4][0]] for b in B if b[3]==j)
def stred(j):
    for b in B:
        if b[3]==j:r=b[4][0];n=len(r)//2;return round(sum(r[::2])/n),round(sum(r[1::2])/n)
# budova jmenovaná v nabídce, která je pod stejným jménem i v mapě: přesná poloha, půdorys a výška střechy v souřadnicích modelu (z laseru)
PR=[(r'budova-69-zlin',{'Areál Svit budova 69':-7.1},'budova 69'),(r'budovy-75-a-76',{'Areál Svit budova 75':-6.2,'Areál Svit budova 76':-6.5},'budovy 75 a 76'),(r'byvaly-hotel-sole',{'Sole':21.9},'bývalý hotel Sole')]
stredM=collections.Counter((x,z) for x,z,t,l in M if (P.get(l) or 'Zlín')=='Zlín' and (x,z) not in UL);O=[];vid=set();ven=collections.Counter()
for x,z,t,l in M:
    d=D[l]
    if not d:ven['bez detailu']+=1;continue
    if d.get('Stav zakázky','')!='aktivní nabídka':ven[d.get('Stav zakázky','?')]+=1;continue
    r=1 if d.get('Typ nabídky')=='pronájem' else 0;s=l.split('/')[-1];tn=d.get('Typ nemovitosti','')
    ds=re.search(r'(?:^|-)(\d)-(kk|\d)(?:-|$)',s);ds=d.get('Dispozice','').replace(' ','') or (ds and ds.group(1)+'+'+ds.group(2)) or ''
    ds=ds if re.fullmatch(r'\d\+(kk|\d)',ds) else (lambda m:m.group(1)+'+'+m.group(2) if m else '')(re.search(r'(?:^|-)(\d)-(kk|\d)(?:-|$)',s))
    pz=re.search(r'(\d[\d ]*)',d.get('Plocha pozemku',d.get('Plocha parcely','')) or '');pl=re.search(r'(\d[\d ]*(?:,\d+)?)',d.get('Celková podlahová plocha',d.get('Užitná plocha','')) or '')
    if re.search(r'garaz|parkovani-v-centru',s) and not re.search(r'byt|dom|dum|vila|vily|-kk-',s):k,n=2,'Garáž / stání'
    elif 'pozem' in tn:k,n=2,'Pozemek';pl=pz or pl
    elif 'chat' in tn or 'chaty' in s:k,n=2,'Chata'
    elif 'investicni' in s:k,n=1,'Činžovní dům'
    elif 'luzka' in s:k,n=0,'Lůžko v pokoji'
    elif 'byt' in tn or re.match(r'\d+-byt-',s):k,n=0,'Ateliér' if 'atelier' in s else 'Byt'
    elif 'komer' in tn or 'zeměd' in tn:k,n=2,'Komerční prostor'
    elif 'garáž' in tn or 'malé objekty' in tn:k,n=2,'Garáž / stání'
    elif 'dom' in tn or 'dům' in tn or 'vil' in tn or re.search('dum|vila',s):k,n=1,'Čtvrtdomek' if 'ctvrtdom' in s else 'Půldomek' if 'puldom' in s or 'poldom' in s else 'Vila' if 'vila' in s else 'Rodinný dům'
    else:k,n=2,tn.capitalize() or 'Nemovitost'
    if n=='Byt' and 'puldom' in s:k,n=1,'Půldomek'
    c=d.get('Cena','');cc=re.match(r'([\d ]+) Kč',c);cc=int(cc.group(1).replace(' ','')) if cc else 0;jed=0 if 'm²' not in c else 2 if 'rok' in c else 1   # 1 = cena za m² měsíčně, 2 = za m² ročně
    u=(P.get(l) or UL.get((x,z)) or '').replace(', Zlín','');X,Y,p=round(x),round(z),0
    if u in('','Zlín') and stredM[(x,z)]>1:X=Y=0;p=1                                    # jen „Zlín“ bez ulice: pouze v seznamu
    HD=0
    for v,j,u2 in PR:
        if re.search(v,s) and all(stred(q) for q in j):HD=[[y,pudorys(q)] for q,y in j.items()];X,Y=stred(next(iter(j)));p=2;u=u2
    pa=d.get('Podlaží','') if k==0 else '';pa=pa+(' z '+d['Počet podlaží v domě'] if pa and d.get('Počet podlaží v domě') else '') if re.fullmatch(r'\d+',pa) else ''
    pl=pl.group(1).strip() if pl else (lambda m:m.group(1) if m and k<2 else '')(re.search(r'-(\d{2,3})-m-2',s))
    key=(r,cc,u,X,Y,pl or ds) if cc and k<2 else (r,n,ds,pl,cc,u,X,Y) if cc else (l,)   # táž nemovitost vyvěšená dvakrát
    if key in vid:ven['stejná dvakrát']+=1;continue
    vid.add(key);m=re.search(r'zlin-(lhotka|malenovice|prstne|mladcova)',s);O.append([X,Y,r,k,n,ds,pl,u if u not in('','Zlín') else 'Zlín-'+m.group(1).capitalize().replace('Prstne','Prštné') if m else 'Zlín',cc,s,p,jed,pa]+([HD] if HD else []))
print('vyřazeno',dict(ven),'zbývá',len(O),collections.Counter((o[2],o[4]) for o in O))
json.dump({'d':sys.argv[3] if len(sys.argv)>3 else time.strftime('%-d. %-m. %Y'),'n':'Agentura Zvonek','w':W+'/nemovitosti/','o':O},open(Z+'zlin_nemovitosti.json','w'),ensure_ascii=False,separators=(',',':'))
for o in O:print(*o,sep=' | ')
