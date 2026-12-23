"""Download UKCP18 Regional monthly data (16 versions, 12 km) and HadUK-Grid v1.3.2 from CEDA.
Needs a CEDA access token: here the session's proxy adds it to requests for dap.ceda.ac.uk."""
import concurrent.futures as cf, os, re, urllib.request as u
R='https://dap.ceda.ac.uk/badc/'; OUT='/home/user/work/dl/ceda/'; os.makedirs(OUT,exist_ok=True)
MEM='01 04 05 06 07 08 09 10 11 12 13 15 23 25 27 29'.split()
def ls(p): return re.findall(r'href="([^"]+\.nc)"',u.urlopen(R+p,timeout=60).read().decode())
def ukcp(a):
    m,v=a; p=f'ukcp18/data/land-rcm/uk/12km/rcp85/{m}/{v}/mon/latest/'; return [p+f for f in ls(p)]
H='ukmo-hadobs/data/insitu/MOHC/HadOBS/HadUK-Grid/v1.3.2.ceda/'
def obs(v):
    a=f'{H}1km/{v}/mon-30y/v20260512/'; b=f'{H}12km/{v}/mon/v20260512/'
    return [a+f for f in ls(a) if '199101-202012' in f or '196101-199012' in f]+[b+f for f in ls(b) if '1991'<=f.split('_')[-1][:4]<='2020']
def get(p):
    o=OUT+p.rsplit('/',1)[1]
    if os.path.exists(o): return o
    for t in range(4):
        try:
            b=u.urlopen(R+p,timeout=180).read(); assert b[:4]==b'\x89HDF' or b[:3]==b'CDF',b[:80]; break
        except Exception:
            if t==3: raise
    open(o+'.part','wb').write(b); os.rename(o+'.part',o); return o
if __name__=='__main__':
    with cf.ThreadPoolExecutor(10) as ex:
        J=[p for L in ex.map(ukcp,[(m,v) for m in MEM for v in ('tasmax','tasmin','pr')]) for p in L]+[p for L in ex.map(obs,('tasmax','tasmin','rainfall')) for p in L]
        print(len(J),flush=True); P=list(ex.map(get,J))
    print(len(P),sum(map(os.path.getsize,P))/1e9)
