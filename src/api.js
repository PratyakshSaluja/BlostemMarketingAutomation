const BASE = import.meta.env.VITE_N8N_BASE;

const URLS = {
  scanSignals: import.meta.env.VITE_N8N_SCAN_SIGNALS_URL || (BASE && `${BASE}/blostem-scan-signals`),
  enrichDmu: import.meta.env.VITE_N8N_ENRICH_DMU_URL || (BASE && `${BASE}/blostem-enrich-dmu`),
  generateOutreach: import.meta.env.VITE_N8N_GENERATE_OUTREACH_URL || (BASE && `${BASE}/blostem-generate-outreach`),
  advanceActivation: import.meta.env.VITE_N8N_ADVANCE_ACTIVATION_URL || (BASE && `${BASE}/blostem-advance-activation`),
};

function unwrap(data) {
  if (Array.isArray(data)) return data.length === 1 ? data[0] : data[0] ?? {};
  return data;
}

async function post(url, body) {
  if (!url) throw new Error('n8n webhook URL not configured. Copy .env.example to .env and fill in your webhook URLs.');
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body ?? {}),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`n8n ${url} ${res.status}: ${text.slice(0, 300)}`);
  }
  return unwrap(await res.json());
}

export const api = {
  scanSignals: () => post(URLS.scanSignals, {}),
  enrichDmu: (companyName, domain) => post(URLS.enrichDmu, { companyName, domain }),
  generateOutreach: (lead, contacts) => post(URLS.generateOutreach, { lead, contacts }),
  advanceActivation: (payload) => post(URLS.advanceActivation, payload),
};
