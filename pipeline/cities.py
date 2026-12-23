"""Add well-known European cities to the pool: the best GHCN-Daily station within 15 km of each city centre.
ghcn.py keeps one low station per 0.75 degree square, which often misses the city people know."""
import sys,json,subprocess,collections,math,io,urllib.request,concurrent.futures as cf,numpy as np,pandas as pd
SOUTH=len(sys.argv)>1 and sys.argv[1]=='south'   # 'south': North Africa, Turkey and the Levant, for southern Europe to match against
C=('MO AG TS LY EG TU IS LE SY JO CY' if SOUTH else 'EI FR BE NL LU GM SP PO IT SZ DA NO SW AU EZ PL HR SI GR').split();D='/home/user/work/data/'
CC=dict(zip(('MA DZ TN LY EG TR IL LB SY JO CY' if SOUTH else 'IE FR BE NL LU DE ES PT IT CH DK NO SE AT CZ PL HR SI GR').split(),C))
st={l[:11]:(float(l[12:20]),float(l[21:30]),float(l[31:37]),l[41:71].strip()) for l in open(D+'stn.txt') if l[:2] in C}
meta=json.load(open(D+'ghcn_meta.json')); st.update({k:tuple(v) for k,v in meta.items() if k in st})   # keeps the hand-fixed longitudes
inv=collections.defaultdict(dict)
for l in open(D+'inv.txt'):
    if l[:2] in C: p=l.split(); inv[p[0]][p[3]]=(int(p[4]),int(p[5]))
ok=[k for k,v in inv.items() if k in st and all(e in v and v[e][0]<=2010 and v[e][1]>=2005 for e in('TMAX','TMIN','PRCP'))]
c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>x.population>="+('50000' if SOUTH else '100000')+"&&!/^PPLX/.test(x.featureCode)&&'"+' '.join(CC)+"'.split(' ').includes(x.country)).map(x=>[x.name,x.country,x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
c=[a for a in c if (27<=a[2]<=42 and -12<=a[3]<=38 if SOUTH else 35<=a[2]<=62 and -12<=a[3]<=26)]; c.sort(key=lambda a:-a[4])
def km(k,a,flip=1): return 111.2*math.hypot(st[k][0]-a[2],(flip*st[k][1]-a[3])*math.cos(math.radians(a[2])))
def dist(k,a): return min(km(k,a),km(k,a,-1)) if abs(st[k][1])<1 and abs(a[3])<1 else km(k,a)   # the station list drops some minus signs between -1 and 0
def one(k):
    for t in range(3):
        try: b=urllib.request.urlopen(f'https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/{k}.csv',timeout=60).read(); break
        except Exception:
            if t==2: return k,None,{}
    d=pd.read_csv(io.BytesIO(b),usecols=['DATE','ELEMENT','DATA_VALUE','Q_FLAG','S_FLAG'],dtype={'DATE':str,'Q_FLAG':str,'S_FLAG':str})
    d=d[d.ELEMENT.isin(['TMAX','TMIN','PRCP'])&d.Q_FLAG.isna()&(d.DATE>='19910101')&(d.DATE<='20201231')]
    y=d.DATE.str[:4].astype(int); m=d.DATE.str[4:6].astype(int); o=[]
    for e in('TMAX','TMIN','PRCP'):
        g=d[d.ELEMENT==e].DATA_VALUE.groupby([y,m]).agg(['mean','count'])
        if not len(g): return k,None,{}
        o.append((g['mean'].where(g['count']>=15)/10).unstack().reindex(index=range(1991,2021),columns=range(1,13)).values)
    return k,np.stack(o),d.S_FLAG.value_counts().to_dict()
near={i:sorted((k for k in ok if dist(k,a)<=15),key=lambda k:dist(k,a))[:4] for i,a in enumerate(c)}
need=sorted({k for v in near.values() for k in v}); print(len(c),'cities',len(need),'stations',flush=True)
with cf.ThreadPoolExecutor(32) as ex: R={k:(a,s) for k,a,s in ex.map(one,need)}
# Normals for 1991-2020. Short records are shifted by how unusual their years were at the three nearest complete stations.
full={k:a for k,a in ((k,R[k][0]) for k in R) if a is not None and np.isfinite(a).sum(1).min()>=24}
g0=np.load(D+'ghcn.npz')
if not SOUTH: full.update({k:g0[k] for k in g0.files if k[:2] in C and np.isfinite(g0[k]).sum(1).min()>=24 and k in st})
def normal(k):
    a=R[k][0]; near3=sorted((j for j in full if j!=k),key=lambda j:math.hypot(st[j][0]-st[k][0],(st[j][1]-st[k][1])*.65))[:3]; o=np.zeros((3,12))
    for v in range(3):
        for m in range(12):
            y=np.isfinite(a[v,:,m]); z=[]
            for j in near3:
                b=full[j][v,:,m]; q=y&np.isfinite(b)
                if q.sum()>=5: z.append(np.nanmean(b)-b[q].mean() if v<2 else np.nanmean(b)/max(b[q].mean(),.05))
            x=a[v,y,m].mean(); o[v,m]=x if not z or y.sum()>=27 else x+np.mean(z) if v<2 else x*np.clip(np.mean(z),.7,1.4)
    return o*np.array([1,1,1])[:,None]*np.where(np.arange(3)[:,None]==2,[31,28.25,31,30,31,30,31,31,30,31,30,31],1)
out={};miss=[];used=set()
for i,a in enumerate(c):
    good=[k for k in near[i] if R[k][0] is not None and np.isfinite(R[k][0]).sum(1).min()>=8 and k not in used]
    if not good:
        if not any(k in used for k in near[i]): miss.append(a[0])
        continue
    n={k:int(np.isfinite(R[k][0]).sum(1).min()) for k in good}; k=max(good,key=lambda k:min(n[k],20)-dist(k,a))   # long record, close to the centre
    used.add(k); out[k]=dict(name=a[0],cc=a[1],lat=a[2],lon=a[3],pop=a[4],km=round(dist(k,a),1),stn=st[k][3],elev=st[k][2],years=n[k],src=''.join(R[k][1]),clim=normal(k).round(2).tolist())
json.dump(out,open(D+('south.json' if SOUTH else 'cities.json'),'w'),ensure_ascii=False)
print(len(out),collections.Counter(v['cc'] for v in out.values())); print('missing',miss)
for v in out.values():
    q=np.array(v['clim'])
    if v['pop']>=450000 or v['years']<20: print(f"{v['name'][:14]:14} {v['cc']} {v['stn'][:18]:18} {v['km']:5} yrs {v['years']} {v['src']:4} Tx {q[0].mean():.1f} Tn {q[1].mean():.1f} P {q[2].sum():.0f}")
