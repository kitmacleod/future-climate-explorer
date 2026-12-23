"""Europe trial: about 50 large cities. Today = E-OBS_EU 0.1 degree; change = UKCP18 Regional over Europe (16 versions);
second opinion = 20 CMIP6 models; matches = towns on the same E-OBS_EU grid, plus North African and Turkish weather stations."""
import json,pickle,sys,numpy as np; sys.path.insert(0,'/home/user/work/src')
from eobs_check import at,la,lo,iy,ix; from pool_eobs import cities,thin,record,NAME,EN; from regional import MEM,VAR
D='/home/user/work/'; A=D+'europe/'; NAME['GB']='United Kingdom'
CAP={'DE':5,'ES':5,'FR':5,'GB':5,'IT':5,'PL':4,'NL':2,'SE':2,'BE':1,'GR':2,'PT':2}; ALWAYS={'Bratislava','Ljubljana','Tallinn','Zürich','Reykjavík','Luxembourg','Nicosia','Valletta','Nice','Bergen','Cork','Cluj-Napoca'}
c=cities(); H=[]; n={}
for a in c:
    if (a[4]>=430000 and n.get(a[1],0)<CAP.get(a[1],1)) or a[0] in ALWAYS:
        r=record(a)
        if r: H.append((a,r)); n[a[1]]=n.get(a[1],0)+1
        else: print('no E-OBS record',a[0])
H.sort(key=lambda h:h[1]['n']); print(len(H),[h[1]['n'] for h in H])
Y=[np.load(D+f'dl/eobs/{v}_years.npy',mmap_mode='r') for v in('maximum_temperature','minimum_temperature','precipitation_amount')]
S=[[11,0,1],[2,3,4],[5,6,7],[8,9,10]]; ND=np.array([31,28.25,31,30,31,30,31,31,30,31,30,31])
E=[[np.load(D+f'dl/eur/{v}_{m}.npz') for v in VAR] for m in MEM]; gla,glo=E[0][0]['lat'],E[0][0]['lon']; X=np.array([[e['c'] for e in m] for m in E])   # member,var,level,month,y,x
C=pickle.load(open(D+'data/cmip_eur.pkl','rb')); drop={'CanESM5-CanOE','EC-Earth3-Veg','EC-Earth3-Veg-LR','CNRM-CM6-1-HR','INM-CM4-8','GFDL-CM4','KACE-1-0-G'}; M=[m for m in C if m not in drop]; print('CMIP6',len(M))
yrs=np.arange(1985,2100); b=(yrs>=1991)&(yrs<=2020)
def sd(y,x):
    j=np.hypot(la[iy]-y,(lo[ix]-x)*np.cos(np.radians(y))).argmin(); z=np.stack([q[:,:,iy[j],ix[j]] for q in Y]).astype('f8'); z[2]*=ND
    f=np.stack([z[v][:,s].mean(1) if v<2 else np.sqrt(z[v][:,s].sum(1)) for v in range(3) for s in S],1); t=np.arange(30.)
    o=[]
    for q in f.T: k=np.isfinite(q); p=np.polyfit(t[k],q[k],1); o.append((q[k]-np.polyval(p,t[k])).std(ddof=2))
    return np.array(o)
def world(m,y,x):
    o=C[m]; g=o['gm'].reshape(115,12).mean(1); g=np.convolve(np.pad(g,10,mode='reflect',reflect_type='odd'),np.ones(21)/21,'valid'); g=g-g.mean(); r=[]
    i=np.clip(np.searchsorted(o['lat'],y)-1,0,len(o['lat'])-2); k=np.clip(np.searchsorted(o['lon'],x)-1,0,len(o['lon'])-2); fy=(y-o['lat'][i])/(o['lat'][i+1]-o['lat'][i]); fx=(x-o['lon'][k])/(o['lon'][k+1]-o['lon'][k])
    for v,q in enumerate(('tasmax','tasmin','pr')):
        a=o[q]; a=(a[:,i,k]*(1-fy)*(1-fx)+a[:,i+1,k]*fy*(1-fx)+a[:,i,k+1]*(1-fy)*fx+a[:,i+1,k+1]*fy*fx).reshape(115,12); w=a[b].mean(0); d=a-w if v<2 else a/w-1; r.append((g[:,None]*d).sum(0)/(g**2).sum())
    return (np.concatenate(r)*1000).round().astype(int).tolist()
out=[]
for a,r in H:
    j=np.unravel_index(np.hypot(gla-a[2],(glo-a[3])*np.cos(np.radians(a[2]))).argmin(),gla.shape); z=X[...,j[0],j[1]]   # member,var,level,month
    d=[[(z[m,:,l]*[[10],[10],[100]]).round().astype(int).ravel().tolist() for m in range(16) if np.isfinite(z[m,:,l]).all()] for l in range(4)]
    out.append(dict(n=r['n'],r=r['c'],lat=r['lat'],lon=r['lon'],clim=r['clim'],sd=sd(a[2],a[3]).round(3).tolist(),d=d,w=[world(m,a[2],a[3]) for m in M]))
P=[q for q in map(record,thin([a for a in c if a[1]!='GB'])) if q]
for f in json.load(open(D+'app/pool.json')):
    if f['c']!='UK': continue
    e,_=at(f['lat'],f['lon'],12)
    if e is not None: P.append(dict(f,c='United Kingdom',clim=(e*100).round().astype(int).ravel().tolist()))
SO=dict(zip('MA DZ TN LY EG TR IL LB SY JO CY'.split(),'Morocco,Algeria,Tunisia,Libya,Egypt,Turkey,Israel,Lebanon,Syria,Jordan,Cyprus'.split(',')))
SN={'Oujda-Angad':'Oujda'}
south=[dict(n='Rishon LeZion' if v['name'].startswith('Rishon') else SN.get(v['name'],v['name']),c=SO[v['cc']],lat=round(v['lat'],3),lon=round(v['lon'],3),clim=(np.array(v['clim'])*100).round().astype(int).ravel().tolist()) for v in json.load(open(D+'data/south.json')).values() if v['cc']!='CY']
P+=south; w=lambda f,L:open(A+f,'w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in L)+'\n]\n')
w('cities.json',out); w('pool.json',P); print('pool',len(P),'south',len(south))
