/* Validate the exact selected recovery preimages before either native send. */
import {validateAssessmentEffects} from '../review-intelligence/assessment-effects.mjs';
import {validateFixtureLibraryCreate} from './fixture-library-effects.mjs';
import {planAc07EvidenceRecovery} from './ac07-evidence-recovery.mjs';

export function qualifyAc07Recovery({site,expected,library,evidenceList,effects,alerts,flows,source,capture,copy,existing,observedAt,now=Date.now()}){
 const age=now-Date.parse(observedAt);if(!Number.isFinite(age)||age<0||age>300000||!expected||!library||!evidenceList||!effects||!flows)throw Error('AC07_FRESH_PREIMAGE_REQUIRED');
 for(const [actual,pinned,template] of [[library,expected.library,101],[evidenceList,expected.evidenceList,100]])if(!pinned||actual.Id!==pinned.Id||actual.Title!==pinned.Title||actual.BaseTemplate!==template||actual.EnableVersioning!==true||actual.HasUniqueRoleAssignments!==false||actual.EnableAssignToEmail!==false||(BigInt(actual.EffectiveBasePermissions?.Low??0)&2n)!==2n)throw Error('AC07_EXACT_TARGET_OR_PERMISSION_REQUIRED');
 if(library.ForceCheckout!==false||library.EnableModeration!==false||library.RootFolder?.ServerRelativeUrl!==expected.folder)throw Error('AC07_LIBRARY_POLICY_CHANGED');
 const keyFields=evidenceList.fields?.filter(f=>f.InternalName==='EvidenceVersionKey')??[];if(keyFields.length!==1||keyFields[0].TypeAsString!=='Text'||keyFields[0].Indexed!==true||keyFields[0].EnforceUniqueValues!==true)throw Error('AC07_UNIQUE_VERSION_KEY_REQUIRED');
 const flowAge=now-Date.parse(flows.observedAt);if(!Array.isArray(existing)||!Array.isArray(alerts)||!Array.isArray(flows.relevantFileTriggers)||flows.relevantFileTriggers.length||!Number.isInteger(flows.definitionsRead)||flows.definitionsRead<1||!Number.isFinite(flowAge)||flowAge>3600000||flowAge<0)throw Error('AC07_EFFECT_SCOPE_REQUIRED');
 if(flows.fileExpected?.id!==expected.library.Id||flows.fileExpected?.title!==expected.library.Title||flows.fileExpected?.folder!==expected.folder||flows.fileExpected?.evidenceVersionKey!==capture?.evidenceVersionKey||flows.fileExpected?.sourceSHA256!==capture?.sha256||flows.fileQualification?.flowInspection?.observedAt!==flows.observedAt||flows.fileQualification?.flowInspection?.definitionsRead!==flows.definitionsRead||flows.fileQualification?.flowInspection?.relevantFileTriggers?.length!==0)throw Error('AC07_CAPTURE_AND_FLOW_BINDING_REQUIRED');
 validateAssessmentEffects({binding:{site,list:evidenceList},effects:effects.evidenceList,qualification:effects.evidenceQualification??null,socket:effects.evidenceSocket??null,alerts,now});
 const fileProof=validateFixtureLibraryCreate({binding:{site,list:library},effects:effects.library,alerts,qualification:flows.fileQualification,expected:flows.fileExpected,now});
 const record=planAc07EvidenceRecovery({source,capture,copy,siteUrl:site,folder:expected.folder,existing});
 return{qualified:true,fileProof,record};
}
