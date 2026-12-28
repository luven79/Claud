import gzip,struct,json,numpy as np
A='/tmp/claude-0/s/296628641854/scratchpad/npmm/ara3d-data/package/assets/'
def pack(f):
    b=gzip.decompress(open(A+f,'rb').read());n=struct.unpack('<I',b[4:8])[0];J=json.loads(b[8:8+n]);o=8+n
    if o%4 and False:o+=4-o%4
    T={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1','Uint16Array':'<u2','Int16Array':'<i2','Int32Array':'<i4','Int8Array':'i1'}
    return J['meta'],{a['name']:np.frombuffer(b,T[a['type']],a['length'],o+a['offset']) for a in J['arrays']},J
