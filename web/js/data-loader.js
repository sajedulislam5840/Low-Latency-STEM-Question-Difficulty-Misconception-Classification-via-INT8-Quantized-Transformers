// Manifest-driven data loader. Entries marked available:false are never fetched,
// so a missing results file cannot cause a failed request.
// All URLs are resolved against document.baseURI, so the site works under a
// GitHub Pages repository prefix such as /riscv-int8-benchmark/.

export const STATES = Object.freeze({
  LOADED: 'loaded',
  UNAVAILABLE: 'unavailable', // declared not yet produced (manifest available:false)
  ERROR: 'error',             // declared available but failed to load or parse
});

const KINDS = ['planned', 'derived', 'reference', 'measured', 'estimated', 'missing'];

export function dataBase(baseURI = document.baseURI) {
  return new URL('data/', baseURI);
}

async function fetchJson(url, fetchImpl) {
  const res = await fetchImpl(url, { cache: 'no-cache' });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.json();
}

export async function loadAll({ base = dataBase(), fetchImpl = globalThis.fetch.bind(globalThis) } = {}) {
  const result = { manifest: null, manifestError: null, datasets: {} };
  try {
    result.manifest = await fetchJson(new URL('manifest.json', base), fetchImpl);
  } catch (err) {
    result.manifestError = String(err.message || err);
    return result;
  }
  const entries = Array.isArray(result.manifest.datasets) ? result.manifest.datasets : [];
  await Promise.all(entries.map(async (e) => {
    const meta = { id: e.id, title: e.title, contract: e.contract, producer: e.producer, path: e.path };
    if (!e.available) {
      result.datasets[e.id] = { ...meta, state: STATES.UNAVAILABLE, data: null, error: null };
      return;
    }
    try {
      const data = await fetchJson(new URL(e.path, base), fetchImpl);
      result.datasets[e.id] = { ...meta, state: STATES.LOADED, data, error: null };
    } catch (err) {
      result.datasets[e.id] = { ...meta, state: STATES.ERROR, data: null, error: String(err.message || err) };
    }
  }));
  return result;
}

// Turn a Quantity from a data file into something safe to display.
// A missing or null value is never rendered as zero.
export function displayQuantity(q, formatter = (v) => String(v)) {
  if (!q || typeof q !== 'object') return { text: 'unavailable', kind: 'missing', unit: '' };
  const kind = KINDS.includes(q.kind) ? q.kind : 'missing';
  if (kind === 'missing' || q.value === null || q.value === undefined || (typeof q.value === 'number' && !Number.isFinite(q.value))) {
    return { text: 'unavailable', kind: 'missing', unit: q.unit || '', reason: q.reason || '' };
  }
  const text = typeof q.value === 'number' ? formatter(q.value) : String(q.value);
  return { text, kind, unit: q.unit || '' };
}
