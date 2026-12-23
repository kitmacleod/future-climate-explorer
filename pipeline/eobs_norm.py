"""30-year monthly normals (1991-2020, or from the start year given) on the E-OBS_EU 0.1 degree grid: high, low (degC) and rainfall (mm per month)."""
import sys,zipfile,glob,os,numpy as np,netCDF4 as nc
v=sys.argv[1]; Y0=int(sys.argv[2]) if len(sys.argv)>2 else 1991; T='' if Y0==1991 else f'_{Y0}'; D='/home/user/work/dl/eobs/'; z=D+v+'.zip'
if zipfile.is_zipfile(z):
    n=zipfile.ZipFile(z).namelist()[0]; p=D+os.path.basename(n)
    if not os.path.exists(p): zipfile.ZipFile(z).extract(n,D)
else: p=z
d=nc.Dataset(p); k=[x for x in d.variables if d[x].ndim==3][0]; X=d[k]; t=nc.num2date(d['time'][:],d['time'].units,only_use_cftime_datetimes=False,only_use_python_datetimes=True)
y=np.array([a.year for a in t]); m=np.array([a.month for a in t]); S=np.zeros((30,12)+X.shape[1:],'f4')
if v!='land_surface_elevation':
    print(k,X.shape,X.chunking(),d.ncattrs()and d.getncattr('E-OBS_version') if 'E-OBS_version' in d.ncattrs() else '',flush=True)
    for a in range(30):
        i=np.where(y==Y0+a)[0]; q=np.ma.filled(X[i[0]:i[-1]+1].astype('f4'),np.nan)
        for b in range(12):
            w=q[m[i]==b+1]; c=np.isfinite(w).sum(0); s=np.nansum(w,0); S[a,b]=np.where(c>=25,s/np.maximum(c,1),np.nan)
        print(Y0+a,end=' ',flush=True)
    n=np.isfinite(S).sum(0).min(0); c=np.where(n>=24,np.nanmean(S,0),np.nan)
    if v[0]=='p': c*=np.array([31,28.25,31,30,31,30,31,31,30,31,30,31])[:,None,None]
    np.save(D+v+T+'_years.npy',S)   # year,month,lat,lon
    np.savez(D+v+T+'.npz',clim=c.astype('f4'),lat=d['latitude'][:].filled(),lon=d['longitude'][:].filled()); print('cells',np.isfinite(c[0]).sum())
