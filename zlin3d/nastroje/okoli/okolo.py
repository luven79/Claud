exec(open('okold.py').read().split("if __name__")[0])
M=lambda lo,la:(lo*20037508.342789244/180,math.log(math.tan(math.pi/4+math.radians(la)/2))*6378137.)
def o(a):
    x,z=a;f=f'okoli/c2_{x}_{z}.jpg'
    if os.path.exists(f) and os.path.getsize(f)>20000:return 'mam'
    p=M(LON0+x/KX,LAT0-(z+2500)/KY);q=M(LON0+(x+2500)/KX,LAT0-z/KY)
    return subprocess.run(['curl','-sL','-m','110','-o',f,'-w','%{http_code} %{content_type}',f'https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export?bbox={p[0]:.2f},{p[1]:.2f},{q[0]:.2f},{q[1]:.2f}&bboxSR=3857&imageSR=3857&size=1250,1250&format=jpg&f=image'],capture_output=True,text=True).stdout
J=[(x,z) for x in range(-9060,5800,2500) for z in range(-8600,5000,2500) if not(x>=A[0] and x+2500<=A[2] and z>=A[1] and z+2500<=A[3])]
with ThreadPoolExecutor(3) as e:R=list(e.map(o,J))
print(len(J),{r:R.count(r) for r in set(R)})
