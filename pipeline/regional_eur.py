"""UKCP18 Regional over Europe (16 versions, 12 km, from CEDA): change from 1991-2020 at each warming level.
Each file is 0.8 GB, so it is downloaded, reduced and deleted. Output: dl/eur/{var}_{member}.npz"""
import os,sys,urllib.request as u,numpy as np,xarray as xr,concurrent.futures as cf,shutil
sys.path.insert(0,'/home/user/work/src'); from regional import GWL,MEM,VAR
R='https://dap.ceda.ac.uk/badc/ukcp18/data/land-rcm/eur/12km/rcp85/'; O='/home/user/work/dl/eur/'; os.makedirs(O,exist_ok=True)
def one(a):
    m,v=a; out=f'{O}{v}_{m}.npz'
    if os.path.exists(out): return
    f=f'{v}_rcp85_land-rcm_eur_12km_{m}_mon_198012-208011.nc'; p=O+f
    for t in range(0 if os.path.exists(p) and os.path.getsize(p)>8.149e8 else 4):
        try:
            with u.urlopen(f'{R}{m}/{v}/mon/latest/{f}',timeout=180) as r, open(p,'wb') as w: shutil.copyfileobj(r,w,1<<20); n=int(r.headers['Content-Length'] or 0)
            assert os.path.getsize(p)>8e8 and (not n or os.path.getsize(p)==n); break
        except Exception as e:
            print(a,repr(e)[:120],flush=True)
            if t==3: raise
    with xr.open_dataset(p,decode_times=False) as x:
        d=x[v]; get=lambda y:d[0,(y-1981)*12:(y-1981)*12+12].values      # model year y = Dec(y-1)..Nov(y)
        mean=lambda s,n:np.roll(sum(get(y).astype('f8') for y in range(s,s+n))/n,-1,0)
        b=mean(1991,30); c=np.stack([np.full(b.shape,np.nan) if s is None else (mean(s,20)-b if v!='pr' else mean(s,20)/np.maximum(b,.05)-1) for s in GWL[m]])
        q=x['rotated_latitude_longitude'].attrs; f0,l0=np.radians(q['grid_north_pole_latitude']),q['grid_north_pole_longitude']
        gx,gy=np.radians(np.meshgrid(x['grid_longitude'].values,x['grid_latitude'].values))   # rotated pole to ordinary latitude and longitude
        lat=np.degrees(np.arcsin(np.sin(gy)*np.sin(f0)+np.cos(gy)*np.cos(gx)*np.cos(f0)))
        lon=(l0+180+np.degrees(np.arctan2(np.cos(gy)*np.sin(gx),np.sin(f0)*np.cos(gy)*np.cos(gx)-np.cos(f0)*np.sin(gy)))+180)%360-180
        np.savez(out[:-4]+'.tmp.npz',c=c.astype('f4'),lat=lat,lon=lon)
    os.rename(out[:-4]+'.tmp.npz',out); os.remove(p); print(a,'done',flush=True)
if __name__=='__main__':
    with cf.ProcessPoolExecutor(4) as ex: [print(f.exception(),flush=True) for f in cf.as_completed([ex.submit(one,a) for a in [(m,v) for m in MEM for v in VAR]]) if f.exception()]
