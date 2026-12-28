import json,struct,numpy as np
def nacti(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);bn=b[28+n:]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=np.dtype(t).itemsize*c;st=v.get('byteStride',s)
        if st==s:r=np.frombuffer(bn,t,a['count']*c,o).reshape(-1,c)
        else:r=np.stack([np.frombuffer(bn,t,c,o+k*st) for k in range(a['count'])])
        r=r.astype('f8') if a.get('normalized') or t=='<f4' else r
        if a.get('normalized'):r=r/{'i1':127,'u1':255,'<i2':32767,'<u2':65535}[t]
        return r
    return J,acc
def mat(n):
    if 'matrix' in n:return np.array(n['matrix'],float).reshape(4,4).T
    M=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);M[:3,:3]=R*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
def dily(f):
    J,acc=nacti(f);O=[]
    def jdi(i,M):
        n=J['nodes'][i];M=M@mat(n)
        if 'mesh' in n:
            for p in J['meshes'][n['mesh']]['primitives']:
                V=acc(p['attributes']['POSITION']);N=acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else None;I=acc(p['indices']).ravel().astype(int) if 'indices' in p else np.arange(len(V))
                V=V@M[:3,:3].T+M[:3,3];N=N@np.linalg.inv(M[:3,:3]) if N is not None else None
                if N is not None:N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
                O.append(dict(uzel=n.get('name'),m=J['materials'][p['material']] if 'material' in p else {},V=V,N=N,I=I,at=list(p['attributes'])))
        for c in n.get('children',[]):jdi(c,M)
    for r in J['scenes'][J.get('scene',0)]['nodes']:jdi(r,np.eye(4))
    return J,O
