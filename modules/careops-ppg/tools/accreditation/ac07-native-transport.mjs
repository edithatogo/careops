/* Exact-target raw transport for the selected AC-07 recovery stages. */
import {createHash} from 'node:crypto';
export function createAc07NativeTransport({request,siteUrl,listId,folder,stage,headers,expectedSHA256}){
 const site=new URL(siteUrl);if(site.protocol!=='https:'||site.username||site.password||site.search||site.hash||!/^[a-f0-9-]{36}$/i.test(listId??'')||!/^[a-f0-9]{64}$/.test(expectedSHA256??'')||!['file','record'].includes(stage)||typeof headers?.Authorization!=='string'||!headers.Authorization.startsWith('Bearer ')||typeof request?.req?.request!=='function')throw Error('AC07_TRANSPORT_BINDING_REQUIRED');
 const base=site.href.replace(/\/$/,'');let url;
 if(stage==='record')url=base+"/_api/web/lists(guid'"+listId+"')/items";
 else{if(typeof folder!=='string'||!folder.startsWith(site.pathname.replace(/\/$/,'')+'/')||/[%'?#]/.test(folder)||folder.split('/').some(v=>v==='.'||v==='..'))throw Error('AC07_FOLDER_REQUIRED');url=base+"/_api/web/GetFolderByServerRelativePath(DecodedUrl='"+encodeURIComponent(folder)+"')/Files/Add(url='NSQHS-SYNTHETIC-EVIDENCE-AC07-V2.txt',overwrite=false)";}
 return{url,async send(input){if(input?.method!=='POST'||input.url!==url||input.maxRedirects!==0||!Buffer.isBuffer(input.body)||input.body.length===0||createHash('sha256').update(input.body).digest('hex')!==expectedSHA256)throw Error('AC07_EXACT_TRANSPORT_REQUIRED');return request.req.request({url,method:'POST',headers:{Authorization:headers.Authorization,Accept:'application/json;odata=verbose','Content-Type':stage==='file'?'application/octet-stream':'application/json;odata=verbose'},data:Buffer.from(input.body),maxRedirects:0,timeout:30000,responseType:'json'});}};
}
