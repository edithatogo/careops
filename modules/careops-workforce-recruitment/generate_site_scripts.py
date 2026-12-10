"""Generate native SharePoint site scripts from the reviewed list contract; offline only."""
import json, uuid, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CONTRACT=json.loads((ROOT/'reference/list-contract.json').read_text())
NAMESPACE=uuid.UUID('ef4ae694-3673-4c64-927c-679e548906e4')
def field_xml(li, f):
    a={'ID':'{'+str(uuid.uuid5(NAMESPACE,li['id']+'/'+f['name']))+'}', 'Name':f['name'], 'StaticName':f['name'],'DisplayName':f['label'],'Type':f['type'],'Required':str(f['required']).upper()}
    if f['indexed']: a['Indexed']='TRUE'
    if f['unique']: a['EnforceUniqueValues']='TRUE'
    if f.get('description'): a['Description']=f['description']
    if f['type']=='Text': a['MaxLength']=str(f['maxLength'])
    if f['type']=='Note': a.update(RichText='FALSE',NumLines='8',AppendOnly='FALSE')
    if f['type']=='Number':
        for k,v in [('Min',f.get('min')),('Max',f.get('max')),('Decimals',f.get('decimals'))]:
            if v is not None: a[k]=str(v)
    if f['type']=='DateTime': a['Format']='DateOnly' if f['dateOnly'] else 'DateTime'
    if f['type']=='Choice': a.update(Format='Dropdown',FillInChoice='FALSE')
    e=ET.Element('Field',a)
    if f['type']=='Choice':
        choices=ET.SubElement(e,'CHOICES')
        for value in f['choices']: ET.SubElement(choices,'CHOICE').text=value
    return ET.tostring(e,encoding='unicode')
def generate():
    dest=ROOT/'site-scripts'; dest.mkdir(exist_ok=True)
    for li in CONTRACT['lists']:
        sub=[{'verb':'setDescription','description':li['description']}]
        sub += [{'verb':'addSPFieldXml','schemaXml':field_xml(li,f),'addToDefaultView':False} for f in li['fields']]
        sub += [{'verb':'addSPView','name':v['name'],'viewFields':v['fields'],'query':v['query'],'rowLimit':100,'isPaged':True,'makeDefault':v['default']} for v in li['views']]
        if 1+len(sub)>30: raise ValueError('Site script exceeds action cap: '+li['title'])
        data={'$schema':'https://developer.microsoft.com/json-schemas/sp/site-design-script-actions.schema.json','actions':[{'verb':'createSPList','listName':li['title'],'templateType':li['template'],'subactions':sub}],'version':1}
        (dest/(li['id']+'.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__': generate()
