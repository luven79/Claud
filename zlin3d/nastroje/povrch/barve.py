"""barve.py – bvm_*.npy → zlin_barvy.webp: vlevo zpevněné po 4 m, vpravo pod sebou ulice, chodníky (barva) a zeleň (poměr k průměru /2) po 8 m"""
import numpy as np,cv2
from PIL import Image
T=np.array([114,112,107],'f4');RF=np.array([168,153,142],'f4');ex=1.5
def al(v,ch=1.25):
    q=np.maximum(v,20)/RF;a=T*np.where(q>1,q**1.1,q**ex);l=a.mean(-1,keepdims=True);return np.clip(l+(a-l)*ch,0,255)
def pad(v,h,w):return np.pad(v,((0,h-v.shape[0]),(0,w-v.shape[1]),(0,0)),'edge')
def zm(v,q,w):v=pad(v.astype('f4'),5000,w*q);return v.reshape(5000//q,q,w,q,3).mean((1,3))
P=al(zm(np.load('bvm_2.npy'),2,2813));S=al(zm(np.load('bvm_0.npy'),4,1408))*.88;F=al(zm(np.load('bvm_1.npy'),4,1408))
g=zm(np.load('bvm_3.npy'),4,1408);G=np.clip((g/np.array([97,102,79],'f4'))**.85*128,0,255)
o=np.zeros((3750,4221,3),'u1');o[:2500,:2813]=P.round();o[2500:,:2813]=[114,112,107];o[:1250,2813:]=S.round();o[1250:2500,2813:]=F.round();o[2500:,2813:]=G.round()
Image.fromarray(o).save('/home/user/Claud/zlin3d/zlin_barvy.webp',quality=88,method=6);import os;print(os.path.getsize('/home/user/Claud/zlin3d/zlin_barvy.webp')/1e6,'MB');Image.fromarray(o[::3,::3]).save('barvn.jpg')
for n,v in(('zpev',P),('ulice',S),('chod',F),('zeleň',G)):print(n,np.percentile(v[::3,::3].reshape(-1,3),[5,50,95],0).round().tolist())
