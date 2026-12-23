"""How the 1961-1990 to 1991-2020 change in E-OBS_EU compares with HadUK-Grid at UK towns, and its spread elsewhere."""
import json,numpy as np
from eobs_check import before,G,cell
D='/home/user/work/app/'; B=before(); P=json.load(open(D+'places.json')); C={c['i']:c for s in range(48) for c in json.load(open(D+f'cells/{s}.json'))}
S=[[5,6,7],[11,0,1]]; R=[];N=[]
for k,p in enumerate(P):
    a,b=cell(p[2],p[3]); c=C[p[4]]; h=(np.array(c['towns'][str(k)])-c['old'][str(k)]).reshape(3,12)/100; e=G[:,:,a,b]-B[:,:,a,b]
    R.append([[x[0,S[0]].mean(),x[1,S[1]].mean(),x[:2].mean()] for x in (h,e)]); N.append(p)
R=np.array(R); ie=np.array([p[1]=='Ireland' for p in N])
for i,n in enumerate(('summer days','winter nights','annual')):
    print(n,'UK HadUK',R[~ie,0,i].mean().round(2),'E-OBS',np.nanmean(R[~ie,1,i]).round(2),'sd of difference',np.nanstd(R[~ie,0,i]-R[~ie,1,i]).round(2),'| Ireland',R[ie,1,i].mean().round(2),np.percentile(R[ie,1,i],[0,10,90,100]).round(2))
for p,r in zip(N,R):
    if p[0] in('Dublin','Cork','Galway','Limerick','Waterford','Letterkenny','Sligo','Kirkwall','Lerwick','London','Edinburgh','Stromness'): print(p[0],r[0].round(2),r[1].round(2))
for h in json.load(open('/home/user/work/europe/cities.json')):
    if not h['old']: print('none',h['n']); continue
    x=(np.array(h['clim'])-h['old']).reshape(3,12)/100; v=(x[0,S[0]].mean(),x[1,S[1]].mean(),x[:2].mean()); print(h['n'],*(round(float(q),1) for q in v),end='; ')
