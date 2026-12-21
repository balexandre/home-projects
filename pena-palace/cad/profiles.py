"""Flatten the installed Bambu H3C presets for the slicer command line. Args: output folder"""
import json,glob,os,sys
B='/mnt/c/Program Files/Bambu Studio/resources/profiles/BBL';O=sys.argv[1];os.makedirs(O,exist_ok=True)
C=['#8D8B86','#F0AE1B','#B3262B','#8C86A6','#E9E4D8','#C9683C','#3F4A54','#2F5D3A','#758C29']   # the ninth is the yellow + green mix, see mix.py
def flat(kind,name):
    j=json.load(open(f'{B}/{kind}/{name}.json'));r={}
    if j.get('inherits'): r=flat(kind,j['inherits'])
    for i in j.get('include',[]): r.update({k:v for k,v in flat(kind,i).items() if k not in('name','type','from','instantiation')})
    r.update(j);r.pop('inherits',None);r.pop('include',None);return r
m=flat('machine','Bambu Lab H3C 0.4 nozzle');p=flat('process','0.12mm High Quality @BBL H3C');f=flat('filament','Bambu PLA Matte @BBL H3C')
p.update({'enable_support':'0','sparse_infill_density':'8%','brim_type':'no_brim','wipe_tower_x':['30'],'wipe_tower_y':['20']})
json.dump(m,open(O+'/machine.json','w'));json.dump(p,open(O+'/process.json','w'))
for i,c in enumerate(C,1): json.dump({**f,'filament_colour':[c]},open(f'{O}/f{i}.json','w'))
print(m['name'],'|',p['name'],p.get('layer_height'),'|',f['name'],{k:m.get(k) for k in('extruder_printable_area','extruder_printable_height')})
