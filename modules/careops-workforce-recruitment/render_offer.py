# SPDX-License-Identifier: Apache-2.0
"""Generate a generic, review-only Word worksheet from a reconciled offer packet.
This deliberately does not accept or edit the organisation's actual offer template.
"""
import argparse
import io
import json
import os
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_STORED

from prepare_migration import digest, json_digest, require

NS='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W='{'+NS+'}'
ET.register_namespace('w',NS)
SECTIONS={'Warning':'Review status','Appointment':'Reviewed appointment inputs',
          'AppointmentExpenses':'Appointment expenses','RefundExpenses':'Refund of appointment expenses',
          'OtherClauses':'Other selected clauses','Provenance':'Draft references'}
WARNING='REVIEW REQUIRED — generic preparation worksheet only. Not an approved or issued letter of offer.'


def element(parent,tag,attrs=None,text=None):
    node=ET.SubElement(parent,W+tag,{W+k:v for k,v in (attrs or {}).items()});node.text=text;return node


def paragraph(parent,text,style=None):
    p=element(parent,'p')
    if style:element(element(p,'pPr'),'pStyle',{'val':style})
    run=element(p,'r')
    # Split only on explicit controls; preserve every other character and spaces.
    require(not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]',text),'invalid-xml-text')
    for part in re.split(r'(\n|\t)',text):
        if part=='\n':element(run,'br')
        elif part=='\t':element(run,'tab')
        elif part:
            t=element(run,'t',text=part);t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    return p


def xml(node):
    # XML parsers normalise literal CR; encode it as an entity for exact round-trip.
    return ET.tostring(node,encoding='utf-8',xml_declaration=True).replace(b'\r',b'&#13;')


def package(document):
    content='''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'''
    rels='''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    stylerels='''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'''
    styles=f'''<w:styles xmlns:w="{NS}"><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:spacing w:after="100" w:line="276" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="100"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:color w:val="254761"/><w:sz w:val="28"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:after="200"/></w:pPr><w:rPr><w:b/><w:color w:val="254761"/><w:sz w:val="36"/></w:rPr></w:style></w:styles>'''
    result=io.BytesIO()
    with ZipFile(result,'w') as archive:
        for name,data in {'[Content_Types].xml':content,'_rels/.rels':rels,'word/document.xml':document,
                          'word/styles.xml':styles,'word/_rels/document.xml.rels':stylerels}.items():
            archive.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=ZIP_STORED)
    return result.getvalue()


def template_bytes():
    doc=ET.Element(W+'document');body=element(doc,'body')
    paragraph(body,'Workforce offer preparation','Title')
    for name,label in SECTIONS.items():
        paragraph(body,label,'Heading1');sdt=element(body,'sdt');props=element(sdt,'sdtPr');element(props,'tag',{'val':name})
        paragraph(element(sdt,'sdtContent'),WARNING if name=='Warning' else '[Not populated]')
    sect=element(body,'sectPr');element(sect,'pgSz',{'w':'11906','h':'16838'});element(sect,'pgMar',{'top':'1250','bottom':'1250','left':'1350','right':'1350','header':'720','footer':'720','gutter':'0'})
    return package(xml(doc))


def extract_sections(data):
    with ZipFile(io.BytesIO(data)) as archive:root=ET.fromstring(archive.read('word/document.xml'))
    result={}
    for sdt in root.findall('.//'+W+'sdt'):
        name=sdt.find(W+'sdtPr/'+W+'tag').get(W+'val')
        require(name not in result,'duplicate-section')
        result[name]=''.join(n.text or '' if n.tag==W+'t' else '\n' if n.tag==W+'br' else '\t' if n.tag==W+'tab' else ''
                             for n in sdt.find(W+'sdtContent').iter())
    return result


def render(packet,template):
    try:
        require(template==template_bytes(),'only-generated-generic-template-supported')
        offer,manifest,snapshot=packet['offer'],packet['manifest'],packet['clauseSnapshot']
        require(packet['status']==offer['OfferState']=='Review required','review-only')
        require(all(offer.get(k) is None for k in ('ApproverRef','ApprovalRef','ApprovedAt','DocumentRef','IssuedAt','AcceptedAt')),'approval-or-issuance-present')
        require(json_digest(manifest)==offer['DraftDigest']==offer['jmow_key'],'draft-digest-mismatch')
        require(digest(template)==manifest['request']['templateSha256'],'template-digest-mismatch')
        require(json_digest(snapshot)==manifest['fullClauseSnapshotDigest'],'clause-snapshot-mismatch')
        meta=manifest['clauses'];require(len(meta)==len(snapshot),'clause-count-mismatch')
        require(json.loads(offer['ClauseKeys'])==meta,'clause-manifest-mismatch')
        require(offer['ApplicationKey']==manifest['appointment']['jmow_key']==manifest['request']['applicationKey'] and
                offer['TemplateRef']==manifest['request']['templateRef'] and offer['TemplateEdition']==manifest['request']['templateEdition'],'offer-reference-mismatch')
        grouped={};other=[]
        for c,m in zip(snapshot,meta):
            require((c['key'],c['edition'],c['digest'],c['approval'])==(m['jmow_key'],m['Edition'],m['ContentDigest'],m['ApprovalRef']) and
                    digest(c['text'].encode('utf-8'))==c['digest'],'clause-content-mismatch')
            kind=m['ClauseKind']
            if kind in ('Appointment expenses','Refund expenses'):
                require(kind not in grouped,'duplicate-expense-kind');grouped[kind]=c['text']
            else:other.append(c['text'])
        values={'AppointmentExpenses':grouped.get('Appointment expenses'),'RefundExpenses':grouped.get('Refund expenses'),'OtherClauses':'\n\n'.join(other) or None}
        require(all(offer[k]==v for k,v in values.items()),'offer-text-mismatch')
        ap=manifest['appointment']
        values={k:v or '[No clause selected; review applicability]' for k,v in values.items()}
        values.update(Warning=WARNING,Appointment='\n'.join(f'{label}: {ap[k]}' for k,label in [('Classification','Classification'),('ContractStart','Start'),('ContractEnd','End'),('Facility','Facility'),('Service','Service')]),
                      Provenance='\n'.join((f"Template edition: {offer['TemplateEdition']}",f"Draft digest: {offer['DraftDigest']}","Confirm actual template, all terms and delegated review before issuance.")))
        with ZipFile(io.BytesIO(template)) as archive:doc=ET.fromstring(archive.read('word/document.xml'))
        for sdt in doc.findall('.//'+W+'sdt'):
            name=sdt.find(W+'sdtPr/'+W+'tag').get(W+'val');content=sdt.find(W+'sdtContent');content.clear();paragraph(content,values[name])
        output=package(xml(doc));require(extract_sections(output)==values,'rendered-text-mismatch');return output
    except (TypeError,KeyError,AttributeError,UnicodeError) as exc:raise ValueError('invalid-offer-packet') from exc


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    t=sub.add_parser('template');t.add_argument('output',type=Path)
    r=sub.add_parser('render');r.add_argument('packet',type=Path);r.add_argument('template',type=Path);r.add_argument('output',type=Path)
    a=parser.parse_args()
    try:
        data=template_bytes() if a.command=='template' else render(json.loads(a.packet.read_text(encoding='utf-8')),a.template.read_bytes())
        with os.fdopen(os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:f.write(data)
        print('Review-only Word worksheet prepared; SHA-256 '+digest(data));return 0
    except (ValueError,OSError):print('Hold: input or output unavailable or invalid');return 2
if __name__=='__main__':raise SystemExit(main())
