/* Apache-2.0. Exact official metadata origins, not a grant to acquire documents. */
export function officialSourceURL(value) {
 if(typeof value!=='string'||/[\\\u0000-\u0020\u007f]/.test(value)||value!==value.trim())throw Error('OFFICIAL_SOURCE_URL_REQUIRED');
 const url=new URL(value);
 if(url.protocol!=='https:'||!['www.safetyandquality.gov.au','www.health.qld.gov.au','www.careers.health.qld.gov.au','www.ahpra.gov.au','www.medicalboard.gov.au','meteor.aihw.gov.au'].includes(url.hostname)||url.username||url.password||url.port||url.hash)throw Error('OFFICIAL_SOURCE_URL_REQUIRED');
 return value;
}
