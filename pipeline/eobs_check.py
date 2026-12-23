"""How E-OBS_EU compares with HadUK-Grid 1 km at UK towns, and with single stations at European cities."""
import json,numpy as np
D='/home/user/work/'; L=[np.load(D+f'dl/eobs/{v}.npz') for v in('maximum_temperature','minimum_temperature','precipitation_amount')]
la,lo=L[0]['lat'],L[0]['lon']; G=np.stack([l['clim'] for l in L]); ok=np.isfinite(G).all((0,1)); iy,ix=np.where(ok)
def before():
    """1961-1990 normals on the same grid"""
    return np.stack([np.load(D+f'dl/eobs/{v}_1961.npz')['clim'] for v in('maximum_temperature','minimum_temperature','precipitation_amount')])
def cell(y,x): return iy[(j:=np.hypot(la[iy]-y,(lo[ix]-x)*np.cos(np.radians(y))).argmin())],ix[j]
def at(y,x,r=25):
    d=np.hypot(la[iy]-y,(lo[ix]-x)*np.cos(np.radians(y)))*111.2; j=d.argmin(); return (G[:,:,iy[j],ix[j]],d[j]) if d[j]<r else (None,d[j])
if __name__=='__main__':
    P=json.load(open(D+'app/places.json')); C={}
    for s in range(48):
        for c in json.load(open(D+f'app/cells/{s}.json')): C[c['i']]=c
    R=[];N=[]
    for k,p in enumerate(P):
        e,d=at(p[2],p[3])
        if e is None: continue
        R.append(np.array(C[p[4]]['towns'][str(k)]).reshape(3,12)/100-e); N.append((p[0],e))
    R=np.array(R); S=[[11,0,1],[2,3,4],[5,6,7],[8,9,10]]
    print('towns',len(R),'of',len(P))
    for v,n in enumerate(('high','low')): print('HadUK 1 km minus E-OBS',n,'DJF MAM JJA SON',[round(R[:,v][:,s].mean(),2) for s in S],'sd',[round(R[:,v][:,s].mean(1).std(),2) for s in S])
    b=np.array([e[2].sum() for _,e in N]); print('rain %',round((R[:,2].sum(1)/b).mean()*100,1),'sd',round((R[:,2].sum(1)/b).std()*100,1))
    for t in('London','Croydon','Birmingham','Manchester','Glasgow','Edinburgh','Norwich','Cardiff'):
        i=[a[0] for a in N].index(t); print(t,R[i,:2].mean(1).round(2),'JJA low',R[i,1,5:8].mean().round(2),'rain',round(R[i,2].sum()))
    ci=json.load(open(D+'data/cities.json')); Z=[]
    for v in ci.values():
        e,d=at(v['lat'],v['lon'])
        if e is None: print('no cell',v['name']); continue
        z=np.array(v['clim'])-e; Z.append(z)
        if v['name'] in('Paris','Toulouse','Nantes','Bordeaux','Rennes','Madrid','Berlin','Milan','Brussels','Amsterdam','Barcelona'): print(v['name'],'station minus E-OBS high/low',z[:2].mean(1).round(2),'JJA low',z[1,5:8].mean().round(2),'rain',round(z[2].sum()))
    Z=np.array(Z); print('stations',len(Z),'mean diff',Z[:,:2].mean((0,2)).round(2),'sd',Z[:,:2].mean(2).std(0).round(2),'rain %',round(np.mean([z[2].sum() for z in Z]),1))
