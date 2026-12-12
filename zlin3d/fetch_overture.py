import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow as pa, sys, concurrent.futures as cf
W,S,E,N = 17.640, 49.210, 17.712, 49.252
OUTD = '/tmp/claude-0/s/296628641854/scratchpad/zlin'
# volitelně: typ W S E N výstupní_složka (např. rozšíření o Rackovou)
if len(sys.argv) > 6: W,S,E,N = map(float, sys.argv[2:6]); OUTD = sys.argv[6]
REL='overturemaps-us-west-2/release/2026-11-18.0/'
s3=fs.S3FileSystem(anonymous=True,region='us-west-2')
def stats(rg, md, name):
    for i in range(md.num_columns):
        c=md.column(i)
        if c.path_in_schema==name and c.statistics is not None and c.statistics.has_min_max:
            return c.statistics.min, c.statistics.max
    return None
def scan(path):
    f=pq.ParquetFile(s3.open_input_file(path))
    out=[]
    for r in range(f.metadata.num_row_groups):
        md=f.metadata.row_group(r)
        xmin=stats(r,md,'bbox.xmin'); xmax=stats(r,md,'bbox.xmax'); ymin=stats(r,md,'bbox.ymin'); ymax=stats(r,md,'bbox.ymax')
        if not xmin: out.append(r); continue
        if xmin[0]<=E and xmax[1]>=W and ymin[0]<=N and ymax[1]>=S: out.append(r)
    if not out: return None
    t=f.read_row_groups(out)
    b=t.column('bbox').combine_chunks()
    import pyarrow.compute as pc
    m=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),E),pc.greater_equal(b.field('xmax'),W)),
              pc.and_(pc.less_equal(b.field('ymin'),N),pc.greater_equal(b.field('ymax'),S)))
    t=t.filter(m)
    return t if t.num_rows else None
typ=sys.argv[1]
files=[x.path for x in s3.get_file_info(fs.FileSelector(REL+typ+'/')) if x.path.endswith('.parquet')]
res=[]
with cf.ThreadPoolExecutor(32) as ex:
    for t in ex.map(scan, files):
        if t is not None: res.append(t)
if res:
    t=pa.concat_tables(res, promote_options='default')
    import os; os.makedirs(OUTD, exist_ok=True); pq.write_table(t, f'{OUTD}/{typ.split("=")[-1]}.parquet')
    print(typ, t.num_rows)
else: print(typ, 0)
