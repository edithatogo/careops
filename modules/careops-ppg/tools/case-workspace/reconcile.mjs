// Copyright 2026 PPG Workbench contributors
// SPDX-License-Identifier: Apache-2.0
/** Exact preimage/no-op planning only; transport and rights stay with existing CLI. */
export function formChange(actual,preimage,desired,{restore=false}={}){
 if([actual,preimage,desired].some(x=>typeof x!=='string'))throw Error('EXACT_NATIVE_STRINGS_REQUIRED');
 const target=restore?preimage:desired,expected=restore?desired:preimage;
 if(actual===target)return {write:false,value:target};
 if(actual!==expected)throw Error('PRESERVE_CONCURRENT_FORM_CHANGE');
 return {write:true,value:target};
}
