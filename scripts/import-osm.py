#!/usr/bin/env python3
"""Build the locally searchable Lebanon directory from an ODbL GeoFabrik .osm.pbf extract.
Run with system Python + GDAL: /usr/bin/python3 scripts/import-osm.py path/to/lebanon.osm.pbf
"""
import os,sys,json,math,collections,datetime,pathlib,tempfile,re
from osgeo import gdal,ogr
gdal.UseExceptions()
root=pathlib.Path(__file__).resolve().parent.parent
src=pathlib.Path(sys.argv[1])
extra='name,name:ar,name:en,amenity,shop,tourism,historic,office,leisure,craft,healthcare,sport,aeroway,public_transport,railway,emergency,place,admin_level,boundary,ISO3166-1,addr:city,addr:town,addr:village,addr:district,addr:suburb,addr:street,website,contact:website,phone,contact:phone,opening_hours,cuisine,operator,brand,wheelchair,delivery,internet_access,organic,takeaway'
base=pathlib.Path('/usr/share/gdal/osmconf.ini').read_text()
for layer in ('points','multipolygons'):
    pattern=r'(\['+layer+r'\][\s\S]*?\nattributes=)[^\n]+'
    base=re.sub(pattern,lambda m:m.group(1)+extra,base,count=1)
base=base.replace('#attribute_name_laundering=no','attribute_name_laundering=no')
cfg=tempfile.NamedTemporaryFile(mode='w',suffix='.ini',delete=False)
cfg.write(base);cfg.close()
gdal.SetConfigOption('OSM_CONFIG_FILE',cfg.name)
gdal.SetConfigOption('OGR_INTERLEAVED_READING','YES')
def field(f,key):
    i=f.GetFieldIndex(key)
    return str(f.GetField(i) or '').strip() if i>=0 else ''
def tag(f,key):return field(f,key)
def category(f):
    am=tag(f,'amenity'); shop=tag(f,'shop'); tour=tag(f,'tourism'); hc=tag(f,'healthcare');office=tag(f,'office');craft=tag(f,'craft');leisure=tag(f,'leisure');aero=tag(f,'aeroway');pub=tag(f,'public_transport'); his=tag(f,'historic');sport=tag(f,'sport');rail=tag(f,'railway')
    if am in ('restaurant','fast_food','food_court','biergarten'):return 'restaurant'
    if am in ('cafe','ice_cream','bar','pub','nightclub'):return 'cafe'
    if am=='hospital' or hc=='hospital':return 'hospital'
    if am=='pharmacy' or hc=='pharmacy':return 'pharmacy'
    if am in ('clinic','doctors','dentist','veterinary') or hc in ('doctor','dentist','clinic','physiotherapist','laboratory','optometrist','centre','rehabilitation','psychotherapist','alternative','counselling','blood_donation','midwife','nurse','podiatrist','speech_therapist','occupational_therapist','sample_collection'):return 'clinic'
    if am in ('school','kindergarten','childcare','music_school','language_school','driving_school','training'):return 'school'
    if am in ('university','college'):return 'university'
    if am in ('bank','atm','bureau_de_change','money_transfer'):return 'finance'
    if am in ('fuel','charging_station','car_wash','vehicle_inspection'):return 'fuel'
    if am in ('place_of_worship','monastery'):return 'worship'
    if am in ('bus_station','taxi','ferry_terminal','car_rental','bicycle_rental','car_sharing','parking','parking_entrance') or aero in ('aerodrome','terminal') or pub in ('station','platform','stop_position') or rail in ('station','halt','tram_stop'):return 'transport'
    if am in ('townhall','courthouse','police','fire_station','post_office','library','public_building','community_centre','social_facility','embassy','prison','social_centre') or office in ('government','diplomatic','ngo','association','foundation','charity','political_party','religion'):return 'public'
    if am in ('cinema','theatre','arts_centre','events_venue','conference_centre','casino') or leisure in ('park','garden','playground','nature_reserve','water_park','amusement_arcade','beach_resort','marina','recreation_ground') or tour in ('attraction','museum','viewpoint','gallery','artwork','theme_park','zoo','aquarium','information') or his:return 'tourism'
    if tour in ('hotel','motel','hostel','guest_house','apartment','chalet','camp_site','caravan_site','resort'):return 'hotel'
    if sport or leisure in ('fitness_centre','sports_centre','pitch','stadium','swimming_pool','fitness_station','track','golf_course'):return 'sports'
    if shop in ('hairdresser','beauty','cosmetics','perfumery','massage','tattoo','nails','barber') or craft in ('hairdresser','beauty'):return 'beauty'
    if office=='estate_agent' or shop=='estate_agent':return 'realestate'
    if shop and shop not in ('vacant','no','closed','disused','abandoned','yes'):return 'shopping'
    if office and office not in ('no','yes','vacant','disused','abandoned'):return 'business'
    if craft and craft not in ('no','yes'):return 'service'
    if am in ('marketplace','restaurant','internet_cafe','ice_cream','laundry','domestic_cleaning','car_repair','recycling','toilets','parcel_locker','vending_machine','mobile_money_agent','food_sharing','bicycle_repair_station','water_point','drinking_water','parcel_locker','post_box','telephone','shelter','studio','coworking_space'):return 'service'
    return ''
def clean(s,n=200):
    return ''.join(ch for ch in s if ch.isprintable()).strip()[:n]
def coordinates(f):
    g=f.GetGeometryRef()
    if g is None or g.IsEmpty():return None
    if g.GetGeometryName()=='POINT':return (g.GetX(),g.GetY())
    try: p=g.PointOnSurface()
    except Exception:p=g.Centroid()
    if p is None or p.IsEmpty():return None
    return (p.GetX(),p.GetY())
def web(s):
    s=clean(s,250)
    if s.startswith(('https://','http://')):return s
    if s.startswith('www.'):return 'https://'+s
    return ''
records=[]; settlements=[]; country=None
ds=gdal.OpenEx(str(src),gdal.OF_VECTOR)
count=0
while True:
    ret=ds.GetNextFeature()
    f=ret[0];ly=ret[1]
    if f is None:break
    layer=ly.GetName();count+=1
    if layer not in ('points','multipolygons'):continue
    if layer=='multipolygons' and tag(f,'boundary')=='administrative' and tag(f,'admin_level')=='2' and (tag(f,'ISO3166-1')=='LB' or tag(f,'name:en')=='Lebanon' or tag(f,'name')=='لبنان'):
        geom=f.GetGeometryRef()
        if geom is not None:country=geom.Clone()
        continue
    place=tag(f,'place')
    if place in ('city','town','village','suburb','hamlet','neighbourhood'):
        nm=clean(tag(f,'name')); ar=clean(tag(f,'name:ar')); en=clean(tag(f,'name:en'))
        if nm or ar or en:
            xy=coordinates(f)
            if xy: settlements.append({'name':nm or ar or en,'ar':ar or nm or en,'en':en or nm or ar,'lat':round(xy[1],6),'lon':round(xy[0],6),'kind':place})
    kind=category(f)
    if not kind:continue
    name=clean(tag(f,'name'));ar=clean(tag(f,'name:ar'));en=clean(tag(f,'name:en'))
    # Exclude anonymous utility/transport points and unnamed non-business attractions to keep results useful.
    if not (name or ar or en) and kind in ('service','transport','tourism','sports','public','fuel','business','realestate','shopping','beauty','worship','finance'):continue
    xy=coordinates(f)
    if not xy:continue
    lon,lat=xy
    if not (33.045<=lat<=34.72 and 35.05<=lon<=36.66):continue
    ident=field(f,'osm_id');wid=field(f,'osm_way_id');prefix='n' if layer=='points' else ('w' if wid else 'r')
    id=prefix+(wid or ident)
    if not (wid or ident):continue
    r={'id':id,'type':kind,'name':name or ar or en,'ar':ar,'en':en,'lat':round(lat,6),'lon':round(lon,6)}
    for dest,fields in [('town',['addr:city','addr:town','addr:village']),('district',['addr:district','addr:suburb']),('street',['addr:street']),('phone',['contact:phone','phone']),('hours',['opening_hours']),('cuisine',['cuisine']),('website',['contact:website','website']),('operator',['operator']),('brand',['brand']),('wheelchair',['wheelchair']),('delivery',['delivery']),('wifi',['internet_access']),('takeaway',['takeaway'])]:
        s=next((tag(f,k) for k in fields if tag(f,k)),'')
        if dest=='website':s=web(s)
        else:s=clean(s,150 if dest!='hours' else 220)
        # A public business contact number is permissible only for business / facility categories.
        if dest=='phone' and kind not in ('restaurant','cafe','pharmacy','hospital','clinic','school','university','shopping','business','beauty','hotel','realestate','service','public','tourism','sports','transport','fuel','finance'):continue
        if s:r[dest]=s
    if tag(f,'amenity'):r['amenity']=clean(tag(f,'amenity'),60)
    if tag(f,'shop'):r['shop']=clean(tag(f,'shop'),60)
    records.append(r)
ds=None
os.unlink(cfg.name)
print('Raw features',count,'records',len(records),'settlements',len(settlements),'boundary',bool(country))
if country:
    def inside(r):
        p=ogr.Geometry(ogr.wkbPoint);p.AddPoint_2D(r['lon'],r['lat']);return country.Intersects(p)
    before=len(records);records=[r for r in records if inside(r)];settlements=[r for r in settlements if inside(r)];print('Country-filtered',before,'->',len(records))
# Resolve likely duplicate point/area records with same category/name within approximately 70 meters;
# preserve the source ID with the richer tags. No invented metadata.
def norm(s):return re.sub(r'[^\w\u0600-\u06ff]','',s.casefold())
records.sort(key=lambda r:(-len(r),r['id']))
seen=collections.defaultdict(list);dedup=[]
for r in records:
    names={norm(x) for x in (r['name'],r['ar'],r['en']) if x}
    duplicate=False
    for name in names:
        for old in seen[(r['type'],name)]:
            if (old['lat']-r['lat'])**2+(old['lon']-r['lon'])**2<.0007**2:
                duplicate=True;break
        if duplicate:break
    if duplicate:continue
    dedup.append(r)
    for name in names:seen[(r['type'],name)].append(r)
records=dedup
# Deduplicate settlements with same normalized name and within ~200 m.
settlements.sort(key=lambda c:({'city':0,'town':1,'village':2,'suburb':3,'hamlet':4,'neighbourhood':5}.get(c['kind'],6),c['name']))
cities=[];seen_city=collections.defaultdict(list)
for c in settlements:
    n=norm(c['ar'])
    if any((x['lat']-c['lat'])**2+(x['lon']-c['lon'])**2<.002**2 for x in seen_city[n]):continue
    cities.append(c);seen_city[n].append(c)
# Display "near" as explicitly an approximation, never invent a street/address.
grid=collections.defaultdict(list)
for c in cities:
    if c['kind'] in ('city','town','village','suburb'):grid[(int(c['lat']*20),int(c['lon']*20))].append(c)
for r in records:
    a,b=int(r['lat']*20),int(r['lon']*20); candidates=[]
    for da in (-1,0,1):
        for db in (-1,0,1):candidates.extend(grid.get((a+da,b+db),[]))
    if candidates:
        near=min(candidates,key=lambda c:(c['lat']-r['lat'])**2+.69*(c['lon']-r['lon'])**2)
        if (near['lat']-r['lat'])**2+.69*(near['lon']-r['lon'])**2<.09**2:
            r['nearAr']=near['ar'];r['nearEn']=near['en']
records.sort(key=lambda r:(r['type'],r['name'].casefold(),r['id']))
counts=dict(collections.Counter(r['type'] for r in records))
out=root/'data';out.mkdir(exist_ok=True)
for name,obj in [('places.json',records),('cities.json',cities),('metadata.json',{'source':'OpenStreetMap contributors, via Geofabrik Lebanon extract','sourceUrl':'https://download.geofabrik.de/asia/lebanon/','license':'ODbL 1.0','licenseUrl':'https://opendatacommons.org/licenses/odbl/','imported':datetime.datetime.now(datetime.timezone.utc).isoformat(),'total':len(records),'categories':counts,'settlements':len(cities),'boundaryFiltered':bool(country)})]:
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps({'count':len(records),'categoryCounts':counts,'cities':len(cities)},ensure_ascii=False,indent=2))
