"""UKCP18 Regional (16 versions) changes by warming level, and HadUK-Grid observations."""
import glob, numpy as np, xarray as xr, concurrent.futures as cf
C='/home/user/work/dl/ceda/'; VAR=['tasmax','tasmin','pr']; DAYS=np.array([31,28.25,31,30,31,30,31,31,30,31,30,31])
# first year of the 20-year window (December to November) at 1.5, 2, 3 and 4 degC: Met Office GWL factsheet, table 1.
# None: the model does not get there by 2100 (27), or the window runs past the end of the regional data in November 2080 (23, 29).
GWL={'01':[2008,2018,2037,2052],'04':[2005,2015,2034,2048],'05':[2008,2020,2040,2055],'06':[2007,2017,2036,2052],'07':[2006,2019,2038,2052],'08':[2007,2020,2041,2058],'09':[2003,2016,2032,2045],'10':[2009,2020,2038,2055],'11':[2006,2017,2036,2052],'12':[2012,2023,2042,2055],'13':[2005,2017,2037,2052],'15':[2007,2020,2041,2056],'23':[2012,2028,2044,None],'25':[2009,2024,2043,2060],'27':[2027,2038,2060,None],'29':[2017,2031,2056,None]}
MEM=list(GWL)
def one(a):
    m,v=a
    with xr.open_dataset(f'{C}{v}_rcp85_land-rcm_uk_12km_{m}_mon_198012-208011.nc',decode_times=False) as x: z=x[v].values[0]
    z=np.roll(z.reshape(100,12,112,82),-1,1)      # model year y = Dec(y-1)..Nov(y); order the months Jan..Dec
    w=lambda s:z[s-1981:s-1981+20].mean(0)
    b=z[1991-1981:2020-1981+1].mean(0)             # 1991-2020
    return np.stack([np.full(b.shape,np.nan) if s is None else (w(s)-b if v!='pr' else w(s)/b-1) for s in GWL[m]])
def changes():
    """-> member, level, var, month, y, x"""
    with cf.ProcessPoolExecutor(3) as ex: r=list(ex.map(one,[(m,v) for m in MEM for v in VAR]))
    return np.array(r).reshape(16,3,4,12,112,82).swapaxes(1,2)
def normals(period='199101-202012'):
    """1 km 30-year normals -> var,month,y,x ; lat ; lon ; first projection coordinates"""
    o=[]
    for v in ('tasmax','tasmin','rainfall'):
        with xr.open_dataset(glob.glob(f'{C}{v}_hadukgrid_uk_1km_mon-30y_{period}.nc')[0],decode_times=False) as x:
            o.append(x[v].values); g=[x[k].values for k in ('latitude','longitude','projection_y_coordinate','projection_x_coordinate')]
    return np.array(o),*g
def series():
    """12 km monthly observations 1991-2020 -> var,year,month,y,x"""
    o=[]
    for v in ('tasmax','tasmin','rainfall'):
        r=[]
        for y in range(1991,2021):
            with xr.open_dataset(f'{C}{v}_hadukgrid_uk_12km_mon_{y}01-{y}12.nc',decode_times=False) as x: r.append(x[v].values); g=[x[k].values for k in ('latitude','longitude','projection_y_coordinate','projection_x_coordinate')]
        o.append(r)
    return np.array(o),*g
