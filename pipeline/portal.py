"""Met Office Climate Data Portal: HadUK-Grid 1991-2020 monthly averages and UKCP18 changes by warming level, 12 km."""
import json, urllib.request as u, urllib.parse as q
B='https://services.arcgis.com/Lq3V5RFuTBC9I7kv/ArcGIS/rest/services/'
g=lambda x:json.loads(u.urlopen(B+x,timeout=90).read())
def table(n):
    L=g(n+'/FeatureServer?f=json')['layers'][0]['id']; out=[]; o=0
    while True:
        r=g(f'{n}/FeatureServer/{L}/query?'+q.urlencode(dict(where='1=1',outFields='*',returnGeometry='false',returnCentroid='true',outSR=4326,resultOffset=o,resultRecordCount=1000,orderByFields='OBJECTID',f='json')))
        F=r.get('features',[]); out+=[dict(f['attributes'],cx=f.get('centroid',{}).get('x'),cy=f.get('centroid',{}).get('y')) for f in F]; o+=len(F)
        if not F or not r.get('exceededTransferLimit'): return out
if __name__=='__main__':
    N=['Monthly_Max_Temperature_Observations_1991_2020','Monthly_Min_Temperature_Observations_1991_2020','Monthly_Precipitation_Observations_1991_2020_12km','Summer_Maximum_Temperature_Change___Projections_12km_grid','Winter_Minimum_Temperature_Change___Projections_12km_grid','Summer_Precipitation_Change___Projections_12km_grid','Winter_Precipitation_Change___Projections_12km_grid','Annual_Average_Temperature_Change___Projections_12km_grid','Summer_Average_Temperature_Change___Projections_12km_grid','Winter_Average_Temperature_Change___Projections_12km_grid']
    D={n:table(n) for n in N}
    json.dump(D,open('/home/user/work/data/portal.json','w'))
    for n in N: print(n,len(D[n]),{k:v for k,v in list(D[n][500].items())[:9]})
