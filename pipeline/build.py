"""Build the UK and Ireland app's data files. Run pool_eobs.py and then pops.py afterwards.
today   : HadUK-Grid v1.3.2 normals at 1 km for UK towns, E-OBS_EU at 0.1 degree for towns in Ireland; 1991-2020, and 1961-1990 for comparison
future  : change in each month from UKCP18 Regional, 16 versions at 12 km, at Met Office warming-level windows
spread  : year-to-year spread 1991-2020, from HadUK-Grid 12 km (UK) or E-OBS_EU (Ireland)
cross-check : 20 CMIP6 models, change per degree of global warming, on a coarse grid
extremes: UKCP18 12 km hot days, hottest summer day and frost days by warming level (Climate Data Portal), UK only
"""
import sys, os, shutil, subprocess; sys.path.insert(0,'/home/user/work/src')
import json, pickle, numpy as np
from eobs_check import at, before, cell, G, la as ela, lo as elo
import irish
from regional import changes, normals, series
D='/home/user/work/data/'
from portal import table
A='/home/user/work/app/'
SEAS=[[11,0,1],[2,3,4],[5,6,7],[8,9,10]]; CM=pickle.load(open(D+'cmip_eur.pkl','rb')); M=[m for m in CM if m not in {'CanESM5-CanOE','EC-Earth3-Veg','EC-Earth3-Veg-LR','CNRM-CM6-1-HR','INM-CM4-8','GFDL-CM4','KACE-1-0-G'}]
P=json.load(open(D+'portal.json'))
for k,n in (('hot','Annual_Count_of_Hot_Days___Projections__12km_grid_'),('frost','Annual_Count_of_Frost_Days_Projections_12km_Grid_070223')):
    if k not in P: P[k]=table(n)
json.dump(P,open(D+'portal.json','w'))
O1,la1,lo1,py1,px1=normals(); OLD=normals('196101-199012')[0]; ok1=np.where(np.isfinite(O1).all((0,1))); y1,x1=la1[ok1],lo1[ok1]
Q,la12,lo12,py,px=series(); ok12=np.isfinite(Q).all((0,1,2))
near=lambda a,b,y,x:np.argmin((a-y)**2+((b-x)*np.cos(np.radians(y)))**2)
km=lambda a,b,y,x:111.2*np.sqrt((a-y)**2+((b-x)*np.cos(np.radians(y)))**2)
c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>['GB','IM'].includes(x.country)&&(x.population>=2000||['Stromness','Scalloway'].includes(x.name))&&!/^PPLX/.test(x.featureCode)).map(x=>[x.name,x.country=='GB'?x.adminCode:x.country,x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
NA=dict(ENG='England',SCT='Scotland',WLS='Wales',NIR='Northern Ireland',IM='Isle of Man'); c.sort(key=lambda x:-x[4])
towns=[]; seen=[]
for n,a,y,x,p in c:
    if n in('City of London','Orkney') or any(s[0]==n and abs(s[1]-y)<.1 for s in seen): continue
    j=near(y1,x1,y,x)
    if km(y1[j],x1[j],y,x)>3: continue
    a1,b1=ok1[0][j],ok1[1][j]; cy_,cx_=np.abs(py-py1[a1]).argmin(),np.abs(px-px1[b1]).argmin()
    if not ok12[cy_,cx_]: d=np.where(ok12,km(la12,lo12,y,x),9e9); cy_,cx_=np.unravel_index(d.argmin(),d.shape)
    seen.append((n,y)); towns.append((n,NA.get(a,a),y,x,p,int(cy_)*82+int(cx_),(O1[:,:,a1,b1]*100).round().astype(int).ravel().tolist(),(OLD[:,:,a1,b1]*100).round().astype(int).ravel().tolist()))
uk=len(towns); B=before(); gy,gx=np.meshgrid(ela,elo,indexing='ij')
def past(y,x,now):
    """1961-1990 in Ireland: today less the average change within 150 km. Single E-OBS cells jump where stations opened, closed or moved."""
    m=(km(gy,gx,y,x)<150)&np.isfinite(B).all((0,1))&np.isfinite(G).all((0,1)); a,b=G[:,:,m].mean(-1),B[:,:,m].mean(-1); return np.concatenate([now[:2]-(a-b)[:2],now[2:]*(b/a)[2:]])
i100=lambda z:(z*100).round().astype(int).ravel().tolist()      # Irish cells are numbered from 10000
land=np.array([[at(la12[a,b],lo12[a,b],7)[0] is not None if -11<lo12[a,b]<-5.3 and 51<la12[a,b]<55.6 else False for b in range(82)] for a in range(112)])
for n,r_,y,x,p in irish.towns():
    e,_=at(y,x,12)
    if e is None: print('no record',n); continue
    d=np.where(land,km(la12,lo12,y,x),9e9); cy_,cx_=np.unravel_index(d.argmin(),d.shape)
    towns.append((n,r_,y,x,p,10000+int(cy_)*82+int(cx_),i100(e),i100(past(y,x,e))))
cells=sorted({t[5] for t in towns}); IR=np.array(cells)>=10000; ci={j:i for i,j in enumerate(cells)}; iy,ix=np.divmod(np.array(cells)%10000,82); cy,cx=la12[iy,ix],lo12[iy,ix]
dl=changes()[...,iy,ix]
Y=np.moveaxis(Q[...,iy,ix],3,0)                                # cell,var,year,month
def feats(c): return np.stack([(c[:,v][...,s].mean(-1) if v<2 else np.sqrt(c[:,v][...,s].sum(-1))) for v in range(3) for s in SEAS],-1)
f=feats(Y); t=np.arange(30)-14.5; f=f-f.mean(1,keepdims=True); f-=np.einsum('y,cyf->cf',t,f)[:,None]/(t**2).sum()*t[:,None]; sd=np.sqrt((f**2).sum(1)/28)
YE=[np.load(f'/home/user/work/dl/eobs/{v}_years.npy',mmap_mode='r') for v in('maximum_temperature','minimum_temperature','precipitation_amount')]; ND=np.array([31,28.25,31,30,31,30,31,31,30,31,30,31])
for i in np.where(IR)[0]:
    a,b=cell(cy[i],cx[i]); z=np.stack([q[:,:,a,b] for q in YE]).astype('f8'); z[2]*=ND; f=feats(z[None])[0]; k=np.isfinite(f).all(1); g=np.stack([q-np.polyval(np.polyfit(t[k],q,1),t[k]) for q in f[k].T]); sd[i]=np.sqrt((g**2).sum(1)/(k.sum()-2))
# places to match against: well-known UK towns kept apart, plus European stations
pool=[]
SKIP={'Bexley','Enfield Town','Hounslow','Sutton','Saint Peters','Kirkconnel','High Peak'}   # suburbs and unfamiliar names
LONG={('Bangor','Northern Ireland'):'Bangor, County Down',('Newport','Wales'):'Newport, Gwent'}
for t in towns[:uk]:
    if t[0] in SKIP or (t[0]!='London' and km(51.509,-.126,t[2],t[3])<28): continue
    gap=min([km(q[2],q[3],t[2],t[3]) for q in pool] or [999])
    if (t[4]>=25000 and gap>=16) or (t[4]>=2000 and gap>=40): pool.append(t)
F=[dict(n=LONG.get(t[:2],t[0]),c='UK',lat=round(t[2],3),lon=round(t[3],3),clim=t[6]) for t in pool]
# CMIP6 change per degree on a coarse grid
GY=np.arange(49.5,61.6,1.5); GX=np.arange(-12,2.1,2); yy,xx=[q.ravel() for q in np.meshgrid(GY,GX,indexing='ij')]; W=np.zeros((20,len(yy),36)); yrs=np.arange(1985,2100); b=(yrs>=1991)&(yrs<=2020)
for j,m in enumerate(M):
    o=CM[m]; t=o['gm'].reshape(115,12).mean(1); t=np.convolve(np.pad(t,10,mode='reflect',reflect_type='odd'),np.ones(21)/21,'valid'); t=t-t.mean()
    i=np.clip(np.searchsorted(o['lat'],yy)-1,0,len(o['lat'])-2); k=np.clip(np.searchsorted(o['lon'],xx)-1,0,len(o['lon'])-2); fy=(yy-o['lat'][i])/(o['lat'][i+1]-o['lat'][i]); fx=(xx-o['lon'][k])/(o['lon'][k+1]-o['lon'][k])
    for v,n in enumerate(('tasmax','tasmin','pr')):
        a=o[n]; a=(a[:,i,k]*(1-fy)*(1-fx)+a[:,i+1,k]*fy*(1-fx)+a[:,i,k+1]*(1-fy)*fx+a[:,i+1,k+1]*fy*fx).reshape(115,12,-1); q=a[b].mean(0); d=a-q if v<2 else a/q-1
        W[j,:,v*12:v*12+12]=np.einsum('y,yms->sm',t,d)/(t**2).sum()
def ext(name,stem,suf=('lower','median','upper')):
    T=P[name]; y=np.array([a['Latitude'] for a in T]); x=np.array([a['Longitude'] for a in T]); out=[]
    for a,b_,ir in zip(cy,cx,IR):
        if ir: out.append(None); continue
        r=T[near(y,x,a,b_)]; q=[]
        for lv in ('01_20','20','30','40'):
            for s in suf:
                ks=[k for k in r if k.startswith(stem(lv)) and k[len(stem(lv)):].strip('_')[:2]==s[:2]]; assert len(ks)==1,(ks,lv,s,list(r)); q.append(round(r[ks[0]],1))
        out.append(q)
    return out
hot=ext('hot',lambda l:'HSD_'+('baseline_' if l=='01_20' else '')+l); frost=ext('frost',lambda l:'FrostDays_'+('baseline_' if l=='01_20' else '')+l)
hd=ext('Summer_Maximum_Temperature_Change___Projections_12km_grid',lambda l:'tasmax_summer_'+('' if l=='01_20' else 'change_')+l)
hb=ext('Summer_Maximum_Temperature_Change___Projections_12km_grid',lambda l:'tasmax_summer_change_'+l)
hd=[a and a[:3]+[round(a[1]-b_[1]+v,1) for v in a[3:]] for a,b_ in zip(hd,hb)]   # hottest summer day, degC
NS=48; own=[[] for _ in cells]
for k,t in enumerate(towns): own[ci[t[5]]].append((k,t[6:8]))
enc=lambda z:None if np.isnan(z).any() else (z*[[10],[10],[100]]).round().astype(int).ravel().tolist()
shutil.rmtree(A+'cells',ignore_errors=True); os.makedirs(A+'cells')
for s in range(NS):
    rec=[dict(i=i,towns={k:v[0] for k,v in own[i]},old={k:v[1] for k,v in own[i]},sd=sd[i].round(3).tolist(),d=[[e for e in (enc(dl[m,l,:,:,i]) for m in range(16)) if e] for l in (1,2,3)],hot=hot[i],frost=frost[i],top=hd[i]) for i in range(len(cells)) if i%NS==s]
    open(f'{A}cells/{s}.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rec)+'\n]\n')
w=lambda f,L:open(A+f,'w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in L)+'\n]\n')
w('pool.json',F); w('places.json',[[t[0],t[1],round(t[2],3),round(t[3],3),ci[t[5]]] for t in towns])
w('world.json',[dict(lat=float(a),lon=float(o),p=(W[:,i]*1000).round().astype(int).tolist()) for i,(a,o) in enumerate(zip(yy,xx))])
print('Irish towns',len(towns)-uk,'towns',len(towns),'cells',len(cells),'UK pool',len(pool),'pool',len(F)); print(subprocess.check_output(['du','-sh',A]).decode())
# check member median against the official 12 km regional medians: summer change 2001-2020 -> 2C
T=P['Summer_Average_Temperature_Change___Projections_12km_grid']; y=np.array([a['Latitude'] for a in T]); x=np.array([a['Longitude'] for a in T]); e=[]
for i in np.where(~IR)[0]:
    r=T[near(y,x,cy[i],cx[i])]; e.append([np.nanmedian(dl[:12,l,:2,5:8,i].mean((1,2)))-(r[f'tas_summer_change_{q}_median'[:31]]-.67*r['tas_summer_change_01_20_median'[:31]]) for l,q in enumerate(('15','20','30','40'))])
print('summer warming, our first 12 versions minus official 12-version median, by level',np.mean(e,0).round(2),'sd',np.std(e,0).round(2))
