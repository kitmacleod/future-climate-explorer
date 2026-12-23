import numpy as np, pickle, json, collections
D='/home/user/work/data/'
R=np.load(D+'ghcn.npz'); meta=json.load(open(D+'ghcn_meta.json')); C=pickle.load(open(D+'cmip.pkl','rb'))
drop={'CanESM5-CanOE','EC-Earth3-Veg','EC-Earth3-Veg-LR','CNRM-CM6-1-HR','INM-CM4-8','GFDL-CM4','KACE-1-0-G'}
M=[m for m in C if m not in drop]
ids=list(R.files); la=np.array([meta[k][0] for k in ids]); lo=np.array([meta[k][1] for k in ids])
nd=np.array([31,28.25,31,30,31,30,31,31,30,31,30,31])
X=np.stack([R[k] for k in ids]); X[:,2]*=nd            # stn,var,yr,mon ; precip mm/month
clim=np.nanmean(X,2)                                   # stn,var,mon
S=[[11,0,1],[2,3,4],[5,6,7],[8,9,10]]
def seas(c):  # ...,var,mon -> 12 features
    o=[]
    for v in range(3):
        for s in S:
            z=c[...,v,:][...,s]; o.append(z.mean(-1) if v<2 else np.sqrt(np.maximum(z.sum(-1),0)))
    return np.stack(o,-1)
F0=seas(clim)
Y=seas(np.moveaxis(X,2,1))                             # stn,yr,feat
yr=np.arange(30)
def sd(y):
    k=np.isfinite(y); p=np.polyfit(yr[k],y[k],1); return (y[k]-np.polyval(p,yr[k])).std(ddof=2)
SD=np.array([[sd(Y[i,:,f]) for f in range(12)] for i in range(len(ids))])
P=np.zeros((len(M),len(ids),3,12)); TS=np.zeros_like(P)*np.nan
yrs=np.arange(1985,2100); b=(yrs>=1991)&(yrs<=2020)
for j,m in enumerate(M):
    o=C[m]; g=o['gm'].reshape(115,12).mean(1); g=np.convolve(np.pad(g,10,mode='reflect',reflect_type='odd'),np.ones(21)/21,'valid'); g=g-g[b].mean()
    glat,glon=o['lat'],o['lon']
    i=np.clip(np.searchsorted(glat,la)-1,0,len(glat)-2); k=np.clip(np.searchsorted(glon,lo)-1,0,len(glon)-2)
    fy=(la-glat[i])/(glat[i+1]-glat[i]); fx=(lo-glon[k])/(glon[k+1]-glon[k])
    for v,n in enumerate(('tasmax','tasmin','pr')):
        a=o[n]; a=a[:,i,k]*(1-fy)*(1-fx)+a[:,i+1,k]*fy*(1-fx)+a[:,i,k+1]*(1-fy)*fx+a[:,i+1,k+1]*fy*fx
        a=a.reshape(115,12,-1); base=a[b].mean(0); d=(a-base) if v<2 else (a/base-1)
        P[j,:,v]=(np.einsum('y,yms->sm',g-g.mean(),d)/((g-g.mean())**2).sum())
        w=np.abs(yrs-yrs[np.argmin(abs(g-1.1))])<=10; TS[j,:,v]=d[w].mean(0).T/1.1
NOW=0.9
def fut(i,G):  # model,var,mon
    dT=G-NOW; c=np.repeat(clim[i][None],len(M),0).copy(); c[:,:2]+=P[:,i,:2]*dT; c[:,2]*=np.maximum(1+P[:,i,2]*dT,.1); return c
def dist(f,i): return np.sqrt((((F0-f)/SD[i])**2).mean(-1))
def km(a,b): 
    r=np.radians; h=np.sin(r(la[a]-la[b])/2)**2+np.cos(r(la[a]))*np.cos(r(la[b]))*np.sin(r(lo[a]-lo[b])/2)**2; return 12742*np.arcsin(np.sqrt(h))
if __name__=='__main__':
    print(len(M),M); uk=la>49
    for v in range(3): print('pattern vs timeslice per K, UK stn mean abs diff of ens-mean',np.abs(P[:,:68,v].mean(0)-TS[:,:68,v].mean(0)).mean().round(3),'mean',P[:,:68,v].mean().round(3))
    nm=lambda k:meta[ids[k]][3][:22]+'/'+ids[k][:2]
    for want in ('EDINBURGH','HEATHROW','DURHAM','OXFORD','BRADFORD','ARMAGH','PLYMOUTH','DYCE','STORNOWAY','WATTISHAM'):
        i=[q for q,k in enumerate(ids) if meta[k][3].startswith(want)][0]
        c=clim[i]; print('\n##',nm(i),'JJA tx %.1f DJF tn %.1f P %d'%(c[0,5:8].mean(),c[1,[11,0,1]].mean(),c[2].sum()), 'now nearest',[(nm(q),round(dist(F0[i],i)[q],2)) for q in np.argsort(dist(F0[i],i))[1:4]])
        for G in(1.5,2,3,4):
            f=fut(i,G); med=np.median(f,0); d=dist(seas(med),i); o=np.argsort(d)[:5]
            votes=collections.Counter(nm(np.argmin(dist(seas(f[j]),i))) for j in range(len(M)))
            print(G,'dT %.1f'%(med[0]-c[0]).mean(),'JJA P%+.0f%%'%(100*(med[2,5:8].sum()/c[2,5:8].sum()-1)),[(nm(q),round(d[q],2)) for q in o],'| votes',votes.most_common(6))
