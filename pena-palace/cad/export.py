"""out/parts.pkl -> out/pena-palace.3mf (one object, one part per colour) and out/stl/*.stl"""
import pickle,os,zipfile,numpy as np
H=os.path.dirname(os.path.abspath(__file__));d,C=pickle.load(open(H+'/out/parts.pkl','rb'))
SLOT={'rock':1,'yellow':2,'red':3,'purple':4,'white':5,'terracotta':6,'slate':7,'dgreen':8,'lgreen':9}   # eight PLA heads, slot 9 is a mix of 2 and 8
NAME={'rock':'Rock and grey stone','yellow':'Yellow walls and gold domes','red':'Red monastery','purple':'Violet tiled wing','white':'Light stone and frames','terracotta':'Roof tiles','slate':'Dome and glass','dgreen':'Conifers and dark ground','lgreen':'Broadleaf trees and light ground'}
os.makedirs(H+'/out/stl',exist_ok=True);obj=[];comp=[];parts=[]
for i,c in enumerate(SLOT,1):
    v,f=d[c];v=np.round(v,4);t=v[f].astype('<f4')
    r=np.zeros(len(f),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]);r['v']=t
    open(f'{H}/out/stl/{SLOT[c]}-{c}.stl','wb').write(b'\0'*80+np.uint32(len(f)).tobytes()+r.tobytes())
    obj.append(f'<object id="{i}" p:UUID="{i:04x}0000-81cb-4c03-9d28-80fed5dfa1dc" type="model"><mesh><vertices>'+''.join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{z:.4f}"/>' for a,b,z in v)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{z}"/>' for a,b,z in f)+'</triangles></mesh></object>')
    comp.append(f'<component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{i:04x}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
    parts.append(f'<part id="{i}" subtype="normal_part"><metadata key="name" value="{NAME[c]}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{SLOT[c]}"/></part>')
NS='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">'
meshes=NS+'<metadata name="BambuStudio:3mfVersion">1</metadata><resources>'+''.join(obj)+'</resources><build/></model>'
model=NS+f'<metadata name="Application">BambuStudio-02.09.00.89</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">Palacio da Pena 1:400</metadata><resources><object id="20" p:UUID="00000001-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>{"".join(comp)}</components></object></resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369"><item objectid="20" p:UUID="00000002-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 165 200 0" printable="1"/></build></model>'
cfg=f'<?xml version="1.0" encoding="UTF-8"?>\n<config><object id="20"><metadata key="name" value="Palacio da Pena"/><metadata key="extruder" value="1"/>{"".join(parts)}</object><plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="Pena"/><metadata key="locked" value="false"/><model_instance><metadata key="object_id" value="20"/><metadata key="instance_id" value="0"/></model_instance></plate></config>'
with zipfile.ZipFile(H+'/out/pena-palace.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.write(H+'/h3c-project-settings.json','Metadata/project_settings.config')   # Bambu Studio crashes without it
    z.writestr('3D/3dmodel.model',model);z.writestr('3D/Objects/object_1.model',meshes);z.writestr('3D/_rels/3dmodel.model.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>');z.writestr('Metadata/model_settings.config',cfg)
print('3mf MB',round(os.path.getsize(H+'/out/pena-palace.3mf')/1e6,1))
