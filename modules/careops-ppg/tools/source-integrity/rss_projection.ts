// Fixed public RSS projections only. No fetch, workbook access or decisions.
interface FeedItem {
  id: string; title: string; primaryLink: string; links: string[];
  updatedOn: string; publishDate: string; summary: string; copyright: string; categories: string[];
}
interface ProjectionRequest { kind: string; mode: string; content: string; }
const FEED = 'https://www.safetyandquality.gov.au/rss.xml';
const METHOD = 'native-FeedItem-canonical-JSON-v1';
const PREFIX = 'https://www.safetyandquality.gov.au/';

function canonicalItem(row: FeedItem): string {
  const keys = ['id','title','primaryLink','links','updatedOn','publishDate','summary','copyright','categories'];
  if (!row || typeof row !== 'object' || Array.isArray(row) || Object.keys(row).length !== keys.length ||
      keys.some(k => !Object.prototype.hasOwnProperty.call(row,k))) throw new Error('feed_item_shape');
  for (const value of [row.id,row.title,row.primaryLink,row.updatedOn,row.publishDate,row.summary,row.copyright]) {
    if (typeof value !== 'string' || value.length > 500000) throw new Error('feed_text_limit');
    utf8(value);
  }
  if (!row.id || row.id.length > 4096 || !row.title) throw new Error('feed_identity_missing');
  for (const values of [row.links,row.categories]) {
    if (!Array.isArray(values) || values.length > 1000 || values.some(v => typeof v !== 'string' || v.length > 8192)) throw new Error('feed_array_limit');
    values.forEach(v => utf8(v));
  }
  for (const link of [row.primaryLink,...row.links]) {
    if (!link.startsWith(PREFIX) || /[\s\\\x00-\x1f\x7f]/.test(link)) throw new Error('feed_locator_outside_scope');
  }
  // Fixed ASCII property keys; values and arrays preserve their native meaning.
  return '{"categories":'+JSON.stringify(row.categories)+',"copyright":'+JSON.stringify(row.copyright)+
    ',"id":'+JSON.stringify(row.id)+',"links":'+JSON.stringify(row.links)+',"primaryLink":'+JSON.stringify(row.primaryLink)+
    ',"publishDate":'+JSON.stringify(row.publishDate)+',"summary":'+JSON.stringify(row.summary)+
    ',"title":'+JSON.stringify(row.title)+',"updatedOn":'+JSON.stringify(row.updatedOn)+'}';
}

function fingerprintFeed(requestJson: string): string {
  if (typeof requestJson !== 'string' || requestJson.length > 2*1024*1024) throw new Error('request_limit');
  const request = JSON.parse(requestJson) as ProjectionRequest;
  if (!request || Array.isArray(request) || Object.keys(request).sort().join(',') !== 'content,kind,mode' ||
      request.kind !== 'ppg-rss-fingerprint-v1' || !['feed','snapshot'].includes(request.mode) ||
      typeof request.content !== 'string' || request.content.length > 1024*1024) throw new Error('request_shape');
  let items: FeedItem[];
  if (request.mode === 'snapshot') {
    const snapshot = JSON.parse(request.content) as {items: FeedItem[]; method: string; sourceURL: string};
    if (!snapshot || Array.isArray(snapshot) || Object.keys(snapshot).sort().join(',') !== 'items,method,sourceURL' ||
        snapshot.method !== METHOD || snapshot.sourceURL !== FEED) throw new Error('snapshot_scope');
    items = snapshot.items;
  } else items = JSON.parse(request.content) as FeedItem[];
  if (!Array.isArray(items) || items.length > 200) throw new Error('feed_item_limit');
  const contentJSON = '{"items":['+items.map(canonicalItem).join(',')+'],"method":'+JSON.stringify(METHOD)+',"sourceURL":'+JSON.stringify(FEED)+'}';
  const bytes = utf8(contentJSON);
  if (bytes.length > 1024*1024) throw new Error('snapshot_byte_limit');
  if (request.mode === 'snapshot' && request.content !== contentJSON) throw new Error('retained_snapshot_changed');
  return JSON.stringify({kind:'ppg-rss-fingerprint-result-v1',sourceURL:FEED,snapshotKey:sha256(bytes),
    contentJSON,payloadBytes:bytes.length,itemCount:items.length,publicationIdentityAssigned:false,
    checkpointAdvanced:false,clinicalApplicabilityAccepted:false});
}

function main(workbook: ExcelScript.Workbook, requestJson: string): string {
  return fingerprintFeed(requestJson);
}

// The existing project-owned UTF-8/SHA-256 routines are appended unchanged below.

function utf8(text: string): number[] {
  const bytes: number[] = [];
  for (let i = 0; i < text.length; i++) {
    let cp = text.charCodeAt(i);
    if (cp >= 0xd800 && cp <= 0xdbff) {
      const lo = text.charCodeAt(++i);
      if (!(lo >= 0xdc00 && lo <= 0xdfff)) throw new Error("invalid_unicode");
      cp = 0x10000 + ((cp - 0xd800) << 10) + lo - 0xdc00;
    } else if (cp >= 0xdc00 && cp <= 0xdfff) throw new Error("invalid_unicode");
    if (cp < 0x80) bytes.push(cp);
    else if (cp < 0x800) bytes.push(0xc0 | (cp >>> 6), 0x80 | (cp & 63));
    else if (cp < 0x10000) bytes.push(0xe0 | (cp >>> 12), 0x80 | ((cp >>> 6) & 63), 0x80 | (cp & 63));
    else bytes.push(0xf0 | (cp >>> 18), 0x80 | ((cp >>> 12) & 63), 0x80 | ((cp >>> 6) & 63), 0x80 | (cp & 63));
  }
  return bytes;
}
function sha256(input: number[]): string {
  const k = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  const h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
  const data = input.slice(); const bits = input.length * 8;
  data.push(0x80); while (data.length % 64 !== 56) data.push(0);
  const high = Math.floor(bits / 0x100000000), low = bits >>> 0;
  for (const word of [high, low]) for (let j = 3; j >= 0; j--) data.push((word >>> (j * 8)) & 255);
  const rr = (v: number, n: number) => (v >>> n) | (v << (32 - n));
  for (let offset = 0; offset < data.length; offset += 64) {
    const w: number[] = [];
    for (let i = 0; i < 16; i++) w[i] = ((data[offset + 4*i] << 24) | (data[offset + 4*i+1] << 16) | (data[offset + 4*i+2] << 8) | data[offset + 4*i+3]) >>> 0;
    for (let i = 16; i < 64; i++) {
      const s0 = rr(w[i-15],7) ^ rr(w[i-15],18) ^ (w[i-15] >>> 3);
      const s1 = rr(w[i-2],17) ^ rr(w[i-2],19) ^ (w[i-2] >>> 10);
      w[i] = (w[i-16] + s0 + w[i-7] + s1) >>> 0;
    }
    let [a,b,c,d,e,f,g,j] = h;
    for (let i = 0; i < 64; i++) {
      const t1 = (j + (rr(e,6)^rr(e,11)^rr(e,25)) + ((e&f)^((~e)&g)) + k[i] + w[i]) >>> 0;
      const t2 = ((rr(a,2)^rr(a,13)^rr(a,22)) + ((a&b)^(a&c)^(b&c))) >>> 0;
      j=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;
    }
    [a,b,c,d,e,f,g,j].forEach((v,i) => { h[i]=(h[i]+v)>>>0; });
  }
  return h.map(v => v.toString(16).padStart(8,"0")).join("");
}
