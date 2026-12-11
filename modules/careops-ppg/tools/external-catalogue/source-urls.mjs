/* Apache-2.0. Exact official metadata origins, not a grant to acquire documents. */
import {readFileSync} from 'node:fs';

const officialHosts = ['www.safetyandquality.gov.au', 'www.ahpra.gov.au',
    'www.medicalboard.gov.au', 'meteor.aihw.gov.au'];
const dnsLabel = /^[a-z0-9][a-z0-9-]{0,62}$/;
const dnsSuffix = /^[a-z]{2,63}$/;

function exactDNSHost(host) {
    if (typeof host !== 'string' || host.length > 253 || host !== host.trim()) return false;
    const labels = host.split('.');
    return labels.length > 1 && dnsSuffix.test(labels.pop())
        && labels.every(label => dnsLabel.test(label) && !label.endsWith('-'));
}

function deploymentHosts() {
    const file = process.env.PPG_OFFICIAL_SOURCE_PROFILE;
    if (!file) return [];
    const profile = JSON.parse(readFileSync(file, 'utf8'));
    if (profile?.schemaVersion !== 1
            || Object.keys(profile).some(key => !['schemaVersion', 'officialHosts', 'policyDirectoryUrl'].includes(key))) {
        throw Error('VERSION_1_OFFICIAL_SOURCE_PROFILE_REQUIRED');
    }
    const hosts = profile.officialHosts;
    if (!Array.isArray(hosts) || !hosts.length || hosts.length > 64 || new Set(hosts).size !== hosts.length
            || hosts.some(host => !exactDNSHost(host))) {
        throw Error('EXACT_OFFICIAL_SOURCE_HOSTS_REQUIRED');
    }
    return hosts;
}

export function officialSourceURL(value) {
    if (typeof value !== 'string' || /[\\#\u0000-\u0020\u007f]/.test(value) || value !== value.trim()) {
        throw Error('OFFICIAL_SOURCE_URL_REQUIRED');
    }
    const url = new URL(value);
    const authority = /^https:\/\/([^/?#]+)/i.exec(value)?.[1];
    if (authority?.toLowerCase().replace(/:443$/, '') !== url.hostname || url.protocol !== 'https:' || url.port
            || ![...officialHosts, ...deploymentHosts()].includes(url.hostname)) {
        throw Error('OFFICIAL_SOURCE_URL_REQUIRED');
    }
    return value;
}
