/* Same-site authenticated browser only. Additive consultation/handoff storage, no case writes. */
async function provisionConsultation({base, config, readOnly=false}) {
  if(typeof base!=='string'||!/^\/(?:sites|teams)\/[A-Za-z0-9][A-Za-z0-9_-]*(?:\/[A-Za-z0-9][A-Za-z0-9_-]*)*$/.test(base))throw Error('Canonical same-site path required');
  if(!config||typeof config.listTitle!=='string'||!config.listTitle.trim())throw Error('List title required');
  const guid=id=>{if(typeof id!=='string'||!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id))throw Error('Invalid native resource identity');return id;};
  const complete=data=>{if(!data||!Array.isArray(data.value)||data.value.length>=5000||Object.keys(data).some(k=>/nextlink|__next/i.test(k))||data.d?.__next)throw Error('Incomplete native collection');return data.value;};
  const formula=value=>String(value??'').replace(/\[([A-Za-z][A-Za-z0-9_]*)\]/g,'$1');
  const headers={Accept:'application/json;odata=nometadata'};
  const get=async p=>{const r=await fetch(base+p,{method:'GET',headers});if(!r.ok)throw Error('Read '+r.status+' '+p);return r.json();};
  const matches=complete(await get('/_api/web/lists?$select=Id,Title&$filter='+encodeURIComponent("Title eq '"+config.listTitle.replaceAll("'","''")+"'")));
  if(matches.length>1)throw Error('Duplicate consultation lists');
  if(matches.length){
    const lp="/_api/web/lists(guid'"+guid(matches[0].Id)+"')";
    const list=await get(lp+'?$select=Id,Title,EnableVersioning,HasUniqueRoleAssignments,ValidationFormula,ValidationMessage,DefaultViewUrl,ItemCount');
    if(list.HasUniqueRoleAssignments||list.EnableVersioning!==true||formula(list.ValidationFormula)!==formula(config.validationFormula)||list.ValidationMessage!==config.validationMessage)throw Error('List control drift; existing settings preserved');
    const fields=complete(await get(lp+'/fields?$select=InternalName,TypeAsString,Required,SchemaXml,Indexed,EnforceUniqueValues,ValidationFormula,DefaultValue'));
    for(const f of config.fields){
      const candidates=fields.filter(x=>x.InternalName===f.name),existing=candidates[0];
      if(candidates.length!==1||existing.TypeAsString!==f.type||existing.Required!==f.required)throw Error('Field drift '+f.name);
      if(config.choices[f.name]){const xml=new DOMParser().parseFromString(existing.SchemaXml,'text/xml');if(JSON.stringify([...xml.querySelectorAll('CHOICE')].map(x=>x.textContent))!==JSON.stringify(config.choices[f.name])||existing.DefaultValue!==config.defaults[f.name])throw Error('Choice/default drift '+f.name);}
    }
    const identity=fields.find(f=>f.InternalName==='EventUID'),hash=fields.find(f=>f.InternalName==='DocumentSHA256');
    if(identity.Indexed!==true||identity.EnforceUniqueValues!==true||formula(hash.ValidationFormula)!=='=LEN(DocumentSHA256)=64'||fields.find(f=>f.InternalName==='Title')?.Required!==false)throw Error('Identity/hash/title control drift');
    const views=complete(await get(lp+'/views?$select=Id,Title,ViewQuery,ServerRelativeUrl,DefaultView'));
    const adoption=[];
    for(const view of config.views){
      const candidates=views.filter(v=>v.Title===view.title),v=candidates[0];
      if(candidates.length!==1||v.ViewQuery.replace(/\s+\/>/g,'/>')!==view.query)throw Error('View drift '+view.title);
      if(view.title==='All consultation and handoff events'&&v.DefaultView!==true)throw Error('Default view drift');
      const current=(await get(lp+"/views(guid'"+guid(v.Id)+"')/ViewFields")).Items;
      if(!Array.isArray(current)||config.viewFields.some(name=>!current.includes(name)))throw Error('View column drift '+view.title);
      adoption.push({title:view.title,id:v.Id,adopted:true});
    }
    return {created:false,added:[],readOnly:true,list,fields:fields.filter(x=>config.fields.some(f=>f.name===x.InternalName)),views,adoption};
  }
  if(readOnly)throw Error('Consultation list absent; read-only audit cannot provision');
  const dr=await fetch(base+'/_api/contextinfo',{method:'POST',headers});if(!dr.ok)throw Error('Digest '+dr.status);
  const digest=(await dr.json()).FormDigestValue;
  const write=async(p,body,merge=false)=>{const r=await fetch(base+p,{method:'POST',headers:{...headers,'Content-Type':'application/json;odata=nometadata','X-RequestDigest':digest,...(merge?{'X-HTTP-Method':'MERGE','IF-MATCH':'*'}:{})},body:JSON.stringify(body)});if(!r.ok)throw Error('Write '+r.status+' '+await r.text());return r.status===204?null:r.json();};
  const list=matches[0]||await write('/_api/web/lists',{Title:config.listTitle,Description:config.description,BaseTemplate:100});
  const lp="/_api/web/lists(guid'"+guid(list.Id)+"')";
  const before=await get(lp+'?$select=HasUniqueRoleAssignments');if(before.HasUniqueRoleAssignments)throw Error('Unexpected permission boundary; no access change attempted');
  const fields=complete(await get(lp+'/fields?$select=InternalName,TypeAsString,Required,SchemaXml'));
  const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
  const added=[];
  for(const f of config.fields){
    const existing=fields.find(x=>x.InternalName===f.name);
    if(existing){
      if(existing.TypeAsString!==f.type||existing.Required!==f.required)throw Error('Field drift '+f.name);
      if(config.choices[f.name]){const xml=new DOMParser().parseFromString(existing.SchemaXml,'text/xml');if(JSON.stringify([...xml.querySelectorAll('CHOICE')].map(x=>x.textContent))!==JSON.stringify(config.choices[f.name]))throw Error('Choice drift '+f.name);}
      continue;
    }
    const xml='<Field Name="'+f.name+'" StaticName="'+f.name+'" DisplayName="'+f.name+'" Type="'+f.type+'" Required="'+(f.required?'TRUE':'FALSE')+'"'+(f.type==='Note'?' RichText="FALSE" NumLines="4"':'')+(f.type==='DateTime'?' Format="DateOnly"':'')+'>'+(config.choices[f.name]?'<CHOICES>'+config.choices[f.name].map(c=>'<CHOICE>'+escape(c)+'</CHOICE>').join('')+'</CHOICES>':'')+(config.defaults[f.name]?'<Default>'+escape(config.defaults[f.name])+'</Default>':'')+'</Field>';
    await write(lp+'/fields/createfieldasxml',{parameters:{SchemaXml:xml,Options:0}});added.push(f.name);
  }
  await write(lp+"/fields/getbyinternalnameortitle('EventUID')",{Indexed:true,EnforceUniqueValues:true},true);
  await write(lp+"/fields/getbyinternalnameortitle('DocumentSHA256')",{ValidationFormula:'=LEN([DocumentSHA256])=64',ValidationMessage:'Record the 64-character hash of the exact document version.'},true);
  await write(lp+"/fields/getbyinternalnameortitle('Title')",{Required:false},true);
  await write(lp,{EnableVersioning:true,ValidationFormula:config.validationFormula,ValidationMessage:config.validationMessage},true);
  const views=complete(await get(lp+'/views?$select=Id,Title,ViewQuery'));
  const result=[];
  for(const view of config.views){
    const existing=views.filter(v=>v.Title===view.title);if(existing.length>1)throw Error('Duplicate view '+view.title);
    let v=existing[0];
    if(v&&v.ViewQuery.replace(/\s+\/>/g,'/>')!==view.query)throw Error('View drift '+view.title);
    if(!v)v=await write(lp+'/views',{Title:view.title,ViewQuery:view.query,RowLimit:50,PersonalView:false});
    const vp=lp+"/views(guid'"+guid(v.Id)+"')";
    const current=(await get(vp+'/ViewFields')).Items;
    for(const name of config.viewFields)if(!current.includes(name))await write(vp+'/ViewFields/addviewfield',{strField:name});
    if(view.title==='All consultation and handoff events')await write(vp,{DefaultView:true},true);
    result.push({title:view.title,id:v.Id,adopted:!!existing.length});
  }
  return {created:!matches.length,added,list:await get(lp+'?$select=Id,Title,EnableVersioning,HasUniqueRoleAssignments,ValidationFormula,DefaultViewUrl,ItemCount'),fields:(await get(lp+'/fields?$select=InternalName,TypeAsString,Required,EnforceUniqueValues')).value.filter(x=>config.fields.some(f=>f.name===x.InternalName)),views:(await get(lp+'/views?$select=Id,Title,ViewQuery,ServerRelativeUrl')).value,adoption:result};
}
