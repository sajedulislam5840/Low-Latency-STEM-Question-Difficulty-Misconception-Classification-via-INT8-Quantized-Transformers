// Pure arithmetic on MLP layer widths. No DOM, no I/O, so Node can test it.
// Everything returned here is DERIVED from the widths, not measured.

export const INT8_PRODUCT_MAX = 16384; // (-128) * (-128)
export const INT32_MAX = 2147483647;
export const SIMD_LANES = 4;

export function layerStats(widths) {
  if (!Array.isArray(widths) || widths.length < 2 || !widths.every(Number.isInteger) || widths.some((w) => w < 1)) {
    throw new Error('layer_widths must be an array of at least two positive integers');
  }
  const layers = [];
  for (let i = 0; i < widths.length - 1; i++) {
    const inputs = widths[i];
    const outputs = widths[i + 1];
    layers.push({
      index: i + 1,
      inputs,
      outputs,
      weights: inputs * outputs,
      biases: outputs,
      macs: inputs * outputs,
      int8WeightBytes: inputs * outputs,
      simdGroups: inputs % SIMD_LANES === 0 ? inputs / SIMD_LANES : null,
    });
  }
  return layers;
}

export function modelStats(widths) {
  const layers = layerStats(widths);
  const sum = (k) => layers.reduce((a, l) => a + l[k], 0);
  const weights = sum('weights');
  const biases = sum('biases');
  const widestInput = Math.max(...layers.map((l) => l.inputs));
  const worstCaseSum = widestInput * INT8_PRODUCT_MAX;
  return {
    layers,
    weights,
    biases,
    parameters: weights + biases,
    macs: weights,
    int8WeightBytes: weights,
    int32BiasBytes: 4 * biases,
    fp32Bytes: 4 * (weights + biases),
    fp32WeightBytes: 4 * weights,
    widestInput,
    worstCaseSum,
    int32Share: worstCaseSum / INT32_MAX,
    simdAligned: layers.every((l) => l.simdGroups !== null),
  };
}

export function share(bytes, regionBytes) {
  if (!Number.isFinite(bytes) || !Number.isFinite(regionBytes) || regionBytes <= 0) return null;
  return bytes / regionBytes;
}

// Formatting helpers (en-US so the output is stable across machines).
export const fmtInt = (n) => (Number.isFinite(n) ? Math.round(n).toLocaleString('en-US') : '—');
export const fmtKiB = (bytes) => (Number.isFinite(bytes) ? (bytes / 1024).toFixed(2) + ' KiB' : '—');
export const fmtPct = (x, d = 1) => (Number.isFinite(x) ? (x * 100).toFixed(d) + ' %' : '—');
