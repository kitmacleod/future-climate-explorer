"""Build the app's data files.
today   : HadUK-Grid v1.3.2 1991-2020 normals at 1 km (UK); GHCN-Daily station normals (rest of Europe)
future  : change in each month from UKCP18 Regional, 16 versions at 12 km, at Met Office warming-level windows
spread  : year-to-year spread from HadUK-Grid 12 km monthly values, 1991-2020
cross-check : 20 CMIP6 models, change per degree of global warming, on a coarse grid
extremes: UKCP18 12 km hot days, hottest summer day and frost days by warming level (Climate Data Portal)
"""
import sys, os, shutil, subprocess; sys.path.insert(0,'/home/user/work/src')
from match import np, json, R, ids, la as sla, lo as slo, clim as sclim, SD, C as CM, M, meta, S as SEAS
from regional import changes, normals, series
D='/home/user/work/data/'
from portal import table
from export_names import FN, CN
A='/home/user/work/app/'
P=json.load(open(D+'portal.json'))
for k,n in (('hot','Annual_Count_of_Hot_Days___Projections__12km_grid_'),('frost','Annual_Count_of_Frost_Days_Projections_12km_Grid_070223')):
    if k not in P: P[k]=table(n)
json.dump(P,open(D+'portal.json','w'))
O1,la1,lo1,py1,px1=normals(); ok1=np.where(np.isfinite(O1).all((0,1))); y1,x1=la1[ok1],lo1[ok1]
Q,la12,lo12,py,px=series(); ok12=np.isfinite(Q).all((0,1,2))
near=lambda a,b,y,x:np.argmin((a-y)**2+((b-x)*np.cos(np.radians(y)))**2)
km=lambda a,b,y,x:111.2*np.sqrt((a-y)**2+((b-x)*np.cos(np.radians(y)))**2)
c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>['GB','IM'].includes(x.country)&&x.population>=2000&&!/^PPLX/.test(x.featureCode)).map(x=>[x.name,x.country=='GB'?x.adminCode:x.country,x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
NA=dict(ENG='England',SCT='Scotland',WLS='Wales',NIR='Northern Ireland',IM='Isle of Man'); c.sort(key=lambda x:-x[4])
towns=[]; seen=[]
for n,a,y,x,p in c:
    if n=='City of London' or any(s[0]==n and abs(s[1]-y)<.1 for s in seen): continue
    j=near(y1,x1,y,x)
    if km(y1[j],x1[j],y,x)>3: continue
    a1,b1=ok1[0][j],ok1[1][j]; cy_,cx_=np.abs(py-py1[a1]).argmin(),np.abs(px-px1[b1]).argmin()
    if not ok12[cy_,cx_]: d=np.where(ok12,km(la12,lo12,y,x),9e9); cy_,cx_=np.unravel_index(d.argmin(),d.shape)
    seen.append((n,y)); towns.append((n,NA.get(a,a),y,x,p,int(cy_)*82+int(cx_),(O1[:,:,a1,b1]*100).round().astype(int).ravel().tolist()))
cells=sorted({t[5] for t in towns}); ci={j:i for i,j in enumerate(cells)}; iy,ix=np.divmod(cells,82); cy,cx=la12[iy,ix],lo12[iy,ix]
dl=changes()[...,iy,ix]
Y=np.moveaxis(Q[...,iy,ix],3,0)                                # cell,var,year,month
def feats(c): return np.stack([(c[:,v][...,s].mean(-1) if v<2 else np.sqrt(c[:,v][...,s].sum(-1))) for v in range(3) for s in SEAS],-1)
f=feats(Y); t=np.arange(30)-14.5; f=f-f.mean(1,keepdims=True); f-=np.einsum('y,cyf->cf',t,f)[:,None]/(t**2).sum()*t[:,None]; sd=np.sqrt((f**2).sum(1)/28)
# places to match against: well-known UK towns kept apart, plus European stations
pool=[]
SKIP={'Bexley','Enfield Town','Hounslow','Sutton','Saint Peters','Kirkconnel','High Peak'}   # suburbs and unfamiliar names
LONG={('Bangor','Northern Ireland'):'Bangor, County Down',('Newport','Wales'):'Newport, Gwent'}
for t in towns:
    if t[0] in SKIP or (t[0]!='London' and km(51.509,-.126,t[2],t[3])<28): continue
    gap=min([km(q[2],q[3],t[2],t[3]) for q in pool] or [999])
    if (t[4]>=25000 and gap>=16) or (t[4]>=2000 and gap>=40): pool.append(t)
F=[dict(n=LONG.get(t[:2],t[0]),c='UK',lat=round(t[2],3),lon=round(t[3],3),clim=t[6]) for t in pool]
CITY=dict(zip('IE FR BE NL LU DE ES PT IT CH DK NO SE AT HR SI GR PL CZ'.split(),'Ireland,France,Belgium,Netherlands,Luxembourg,Germany,Spain,Portugal,Italy,Switzerland,Denmark,Norway,Sweden,Austria,Croatia,Slovenia,Greece,Poland,Czechia'.split(',')))
EN={'Köln':'Cologne','Sevilla':'Seville','Frankfurt am Main':'Frankfurt','Göteborg':'Gothenburg','Hannover':'Hanover','Nürnberg':'Nuremberg','Gasteiz / Vitoria':'Vitoria-Gasteiz','Halle (Saale)':'Halle','Donostia / San Sebastián':'San Sebastián','Genève':'Geneva','Castelló de la Plana':'Castellón de la Plana','Cadiz':'Cádiz','Irákleion':'Heraklion','Padova':'Padua','Lárisa':'Larissa','Ludwigshafen am Rhein':'Ludwigshafen'}
big=[]
for k,v in json.load(open('/home/user/work/data/cities.json')).items():   # largest first
    if all(km(q[1]['lat'],q[1]['lon'],v['lat'],v['lon'])>=20 for q in big) and v['name'] not in('Terrassa','Badalona','Sabadell','Torrevieja'): big.append((k,v))
F+=[dict(n=EN.get(v['name'],v['name']),c=CITY[v['cc']],lat=round(v['lat'],3),lon=round(v['lon'],3),clim=(np.array(v['clim'])*100).round().astype(int).ravel().tolist()) for k,v in big]
ck={k for k,_ in big}
F+=[dict(n=FN.get(k) or meta[k][3].split('/')[0].title(),c=CN[k[:2]],lat=round(sla[i],3),lon=round(slo[i],3),clim=(sclim[i]*100).round().astype(int).ravel().tolist()) for i,k in enumerate(ids) if k[:2]!='UK' and k not in ck and min(km(v['lat'],v['lon'],sla[i],slo[i]) for _,v in big)>=20]
# CMIP6 change per degree on a coarse grid
GY=np.arange(49.5,61.1,1.5); GX=np.arange(-8,2.1,2); yy,xx=[q.ravel() for q in np.meshgrid(GY,GX,indexing='ij')]; W=np.zeros((20,len(yy),36)); yrs=np.arange(1985,2100); b=(yrs>=1991)&(yrs<=2020)
for j,m in enumerate(M):
    o=CM[m]; t=o['gm'].reshape(115,12).mean(1); t=np.convolve(np.pad(t,10,mode='reflect',reflect_type='odd'),np.ones(21)/21,'valid'); t=t-t.mean()
    i=np.clip(np.searchsorted(o['lat'],yy)-1,0,len(o['lat'])-2); k=np.clip(np.searchsorted(o['lon'],xx)-1,0,len(o['lon'])-2); fy=(yy-o['lat'][i])/(o['lat'][i+1]-o['lat'][i]); fx=(xx-o['lon'][k])/(o['lon'][k+1]-o['lon'][k])
    for v,n in enumerate(('tasmax','tasmin','pr')):
        a=o[n]; a=(a[:,i,k]*(1-fy)*(1-fx)+a[:,i+1,k]*fy*(1-fx)+a[:,i,k+1]*(1-fy)*fx+a[:,i+1,k+1]*fy*fx).reshape(115,12,-1); q=a[b].mean(0); d=a-q if v<2 else a/q-1
        W[j,:,v*12:v*12+12]=np.einsum('y,yms->sm',t,d)/(t**2).sum()
def ext(name,stem,suf=('lower','median','upper')):
    T=P[name]; y=np.array([a['Latitude'] for a in T]); x=np.array([a['Longitude'] for a in T]); out=[]
    for a,b_ in zip(cy,cx):
        r=T[near(y,x,a,b_)]; q=[]
        for lv in ('01_20','15','20','30','40'):
            for s in suf:
                ks=[k for k in r if k.startswith(stem(lv)) and k[len(stem(lv)):].strip('_')[:2]==s[:2]]; assert len(ks)==1,(ks,lv,s,list(r)); q.append(round(r[ks[0]],1))
        out.append(q)
    return out
hot=ext('hot',lambda l:'HSD_'+('baseline_' if l=='01_20' else '')+l); frost=ext('frost',lambda l:'FrostDays_'+('baseline_' if l=='01_20' else '')+l)
hd=ext('Summer_Maximum_Temperature_Change___Projections_12km_grid',lambda l:'tasmax_summer_'+('' if l=='01_20' else 'change_')+l)
hb=ext('Summer_Maximum_Temperature_Change___Projections_12km_grid',lambda l:'tasmax_summer_change_'+l)
hd=[a[:3]+[round(a[1]-b_[1]+v,1) for v in a[3:]] for a,b_ in zip(hd,hb)]   # hottest summer day, degC
NS=48; own=[[] for _ in cells]
for k,t in enumerate(towns): own[ci[t[5]]].append((k,t[6]))
enc=lambda z:None if np.isnan(z).any() else (z*[[10],[10],[100]]).round().astype(int).ravel().tolist()
shutil.rmtree(A+'cells',ignore_errors=True); os.makedirs(A+'cells')
for s in range(NS):
    rec=[dict(i=i,towns=dict(own[i]),sd=sd[i].round(3).tolist(),d=[[e for e in (enc(dl[m,l,:,:,i]) for m in range(16)) if e] for l in range(4)],hot=hot[i],frost=frost[i],top=hd[i]) for i in range(len(cells)) if i%NS==s]
    open(f'{A}cells/{s}.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rec)+'\n]\n')
w=lambda f,L:open(A+f,'w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in L)+'\n]\n')
w('pool.json',F); w('places.json',[[t[0],t[1],round(t[2],3),round(t[3],3),ci[t[5]]] for t in towns])
w('world.json',[dict(lat=float(a),lon=float(o),p=(W[:,i]*1000).round().astype(int).tolist()) for i,(a,o) in enumerate(zip(yy,xx))])
print('towns',len(towns),'cells',len(cells),'UK pool',len(pool),'pool',len(F)); print(subprocess.check_output(['du','-sh',A]).decode())
# check member median against the official 12 km regional medians: summer change 2001-2020 -> 2C
T=P['Summer_Average_Temperature_Change___Projections_12km_grid']; y=np.array([a['Latitude'] for a in T]); x=np.array([a['Longitude'] for a in T]); e=[]
for i in range(len(cells)):
    r=T[near(y,x,cy[i],cx[i])]; e.append([np.nanmedian(dl[:12,l,:2,5:8,i].mean((1,2)))-(r[f'tas_summer_change_{q}_median'[:31]]-.67*r['tas_summer_change_01_20_median'[:31]]) for l,q in enumerate(('15','20','30','40'))])
print('summer warming, our first 12 versions minus official 12-version median, by level',np.mean(e,0).round(2),'sd',np.std(e,0).round(2))
