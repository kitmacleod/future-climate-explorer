import pandas as pd, numpy as np, xarray as xr, gcsfs, concurrent.futures as cf, warnings, pickle, time
warnings.filterwarnings('ignore'); D='/home/user/work/data/'
d=pd.read_csv(D+'cm.csv'); V=['tas','pr','tasmax','tasmin']
d=d[(d.table_id=='Amon')&d.variable_id.isin(V)&d.experiment_id.isin(['historical','ssp585'])]
fs=gcsfs.GCSFileSystem(token='anon'); jobs=[]
for m,g in d.groupby('source_id'):
    c=g.groupby('member_id').apply(lambda x:len(set(zip(x.experiment_id,x.variable_id)))); c=[x for x in c.index if c[x]==8]
    if c: 
        c.sort(key=lambda s:(int(s.split('i')[0][1:]),len(s),s)); jobs.append((m,c[0]))
print(len(jobs),jobs,flush=True)
def op(m,r,e,v):
    z=d[(d.source_id==m)&(d.member_id==r)&(d.experiment_id==e)&(d.variable_id==v)].sort_values(['grid_label','version']).iloc[-1].zstore
    x=xr.open_zarr(fs.get_mapper(z),consolidated=True)[v]
    x=x.rename({a:b for a,b in(('latitude','lat'),('longitude','lon')) if a in x.dims}); return x
def one(j):
    m,r=j; t=time.time()
    try:
        o={}
        for v in V:
            parts=[]
            for e,s in(('historical',slice('1985','2014')),('ssp585',slice('2015','2099'))):
                x=op(m,r,e,v).sel(time=s).load(); 
                if v=='tas':
                    w=np.cos(np.deg2rad(x.lat)); parts.append((x.weighted(w).mean(['lat','lon'])))
                x=x.assign_coords(lon=((x.lon+180)%360)-180).sortby('lon').sortby('lat').sel(lat=slice(30,72),lon=slice(-26,36)); 
                o[v,e]=x.drop_vars([c for c in x.coords if c not in('time','lat','lon')]).values.astype('f4'); la,lo=x.lat.values,x.lon.values
            if v=='tas': o['gm']=np.concatenate([p.values for p in parts])
        for v in V: o[v]=np.concatenate([o.pop((v,'historical')),o.pop((v,'ssp585'))])
        assert o['tas'].shape[0]==115*12,o['tas'].shape
        o['lat'],o['lon']=la,lo; print(m,r,round(time.time()-t),o['tas'].shape,flush=True); return m,o
    except Exception as ex: print('FAIL',m,repr(ex)[:150],flush=True); return m,None
with cf.ThreadPoolExecutor(5) as ex: R={m:o for m,o in ex.map(one,jobs) if o}
pickle.dump(R,open(D+'cmip_eur.pkl','wb')); print('models',len(R))
