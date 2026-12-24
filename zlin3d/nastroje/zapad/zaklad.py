import json,subprocess,shutil,os,numpy as np,sys
Z='/home/user/Claud/zlin3d/';M='/tmp/claude-0/s/296628641854/scratchpad/mal/';os.chdir(M+'w')
subprocess.run(['python3',Z+'build_data.py',M+'ov','zlin.json'],check=True)
for a in(['add_parking.py',M+'ov/infrastructure.parquet'],['add_lamps_culverts.py',M+'ov/infrastructure.parquet',M+'ov/water.parquet'],['add_pitch_sport.py',M+'ov/land_use.parquet']):
    s=open(Z+a[0]).read().replace('-3400 < pts[0] < 3900 and -2900 < pts[1] < 3100','-7250 < pts[0] < -3400 and -550 < pts[1] < 3200');open('t_'+a[0],'w').write(s);subprocess.run(['python3','t_'+a[0]]+a[1:],check=True)
D=json.load(open('zlin.json'));O=json.load(open(Z+'zlin.json'));json.dump(D['b'],open('ovb.json','w'));D['b']=[]
k=lambda e:json.dumps(e[3] if len(e)>3 and isinstance(e[3],list) else e)
geo={'r':lambda e:tuple(e[3]),'w':lambda e:tuple(e[0]),'wl':lambda e:tuple(e[2]),'g':lambda e:(e[0],*e[1][0]),'pk':tuple,'tl':tuple,'tp':tuple}
for q,f in geo.items():
    S={f(e) for e in O[q]};n=len(D[q]);D[q]=[e for e in D[q] if f(e) not in S];print(q,n,'->',len(D[q]))
print(len(D['sl'])//2);json.dump(D,open('zlin.json','w'),separators=(',',':'),ensure_ascii=False);np.save('strechy.npy',np.zeros((15000,3),'u1'));json.dump([],open('casti_st.json','w'));json.dump({},open('str.json','w'));json.dump([],open('domy2.json','w'));json.dump({'n':[],'c':{}},open('zlin_domy.json','w'))
