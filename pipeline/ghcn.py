import pandas as pd, numpy as np, collections, io, urllib.request, concurrent.futures as cf, json, math
D='/home/user/work/data/'
C='UK EI IM JE GK FR BE NL LU GM SP PO IT SZ DA NO SW AU EZ PL HR SI GR'.split()
st={l[:11]:(float(l[12:20]),float(l[21:30]),float(l[31:37]),l[41:71].strip()) for l in open(D+'stn.txt') if l[:2] in C}
inv=collections.defaultdict(dict)
for l in open(D+'inv.txt'):
    if l[:2] in C: p=l.split(); inv[p[0]][p[3]]=(int(p[4]),int(p[5]))
ok=[k for k,v in inv.items() if all(e in v and v[e][0]<=1996 and v[e][1]>=2015 for e in('TMAX','TMIN','PRCP')) and k in st]
# thin non-UK to 0.75deg cells, elevation<=700m
sel=[k for k in ok if k[:2] in('UK','EI','IM','JE','GK')]; seen=set()
rest=[k for k in ok if k not in sel and -12<=st[k][1]<=20 and 35<=st[k][0]<=62 and st[k][2]<=700]
rest.sort(key=lambda k:(k[2]=='M',st[k][2]))
for k in rest:
    c=(math.floor(st[k][0]/.75),math.floor(st[k][1]/.75))
    if c not in seen: seen.add(c); sel.append(k)
print(len(ok),len(sel),collections.Counter(k[:2] for k in sel),flush=True)
def one(k):
    for a in range(3):
        try:
            b=urllib.request.urlopen(f'https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/{k}.csv',timeout=60).read(); break
        except Exception as e:
            if a==2: return k,None
    d=pd.read_csv(io.BytesIO(b),usecols=['DATE','ELEMENT','DATA_VALUE','Q_FLAG'],dtype={'DATE':str,'Q_FLAG':str})
    d=d[d.ELEMENT.isin(['TMAX','TMIN','PRCP'])&d.Q_FLAG.isna()&(d.DATE>='19910101')&(d.DATE<='20201231')]
    d['y']=d.DATE.str[:4].astype(int); d['m']=d.DATE.str[4:6].astype(int)
    out={}
    for e,g in d.groupby('ELEMENT'):
        q=g.groupby(['y','m']).DATA_VALUE.agg(['mean','count'])
        s=(q['mean'].where(q['count']>=25)/10).unstack('m').reindex(index=range(1991,2021),columns=range(1,13))
        out[e]=s.values
    if len(out)<3: return k,None
    a=np.stack([out['TMAX'],out['TMIN'],out['PRCP']])  # var,yr,mon
    n=np.isfinite(a).sum(1)
    return k,(a if n.min()>=20 else None)
with cf.ThreadPoolExecutor(24) as ex: res=list(ex.map(one,sel))
R={k:a for k,a in res if a is not None}
np.savez(D+'ghcn.npz',**R); json.dump({k:st[k] for k in R},open(D+'ghcn_meta.json','w'))
print(len(R),collections.Counter(k[:2] for k in R)); print('UK dropped',[st[k][3] for k,a in res if a is None and k[:2]=='UK'])
