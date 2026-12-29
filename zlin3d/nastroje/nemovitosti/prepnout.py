"""python3 prepnout.py vyp|zap – schová nebo vrátí nemovitosti v modelu. Mění jen zlin_nemovitosti.json, stačí vydat tento jeden soubor.
vyp: nabídky se odloží do nabidky_zaloha.json a v modelu nezbude tlačítko, cedulky ani data. zap: vrátí je (jinak načíst znovu zvonek.py)."""
import sys,json,os
D=os.path.dirname(os.path.abspath(__file__));F=D+'/../../zlin_nemovitosti.json';Z=D+'/nabidky_zaloha.json';q=json.load(open(F))
def uloz(p,d):json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
if sys.argv[1]=='vyp':
    if q.get('z')==0:sys.exit('už je vypnuto')
    uloz(Z,q);uloz(F,{'z':0});print('vypnuto, odloženo',len(q['o']))
else:
    if q.get('z')!=0:sys.exit('už je zapnuto')
    q=json.load(open(Z));uloz(F,q);print('zapnuto',len(q['o']),'nabídek ze dne',q['d'],'– staré nabídky nejdřív obnovit zvonek.py')
