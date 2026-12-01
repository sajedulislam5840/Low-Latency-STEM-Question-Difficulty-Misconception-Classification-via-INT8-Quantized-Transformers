// Run: node --test tests/web/   (no dependencies)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { modelStats, layerStats, share, fmtKiB } from '../../web/js/model-calc.js';
import { displayQuantity, loadAll, STATES } from '../../web/js/data-loader.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'web');
const cfg = JSON.parse(readFileSync(join(root, 'data', 'model-configs.json'), 'utf8'));
const byId = Object.fromEntries(cfg.models.map((m) => [m.id, m]));

test('widths in model-configs.json match the approved architectures', () => {
  assert.deepEqual(byId.small.layer_widths, [28, 64, 64, 2]);
  assert.deepEqual(byId.medium.layer_widths, [28, 256, 256, 128, 2]);
  assert.deepEqual(byId.large.layer_widths, [28, 512, 512, 512, 256, 2]);
  assert.equal(byId.medium.milestone, 'mandatory');
});

// Expected values computed by hand from the widths (in x out summed), independent of the code under test.
test('Small: 6,016 MACs, 130 biases', () => {
  const s = modelStats(byId.small.layer_widths);
  assert.equal(s.macs, 28 * 64 + 64 * 64 + 64 * 2);
  assert.equal(s.macs, 6016); assert.equal(s.biases, 130); assert.equal(s.parameters, 6146);
  assert.equal(s.int8WeightBytes, 6016);
});
test('Medium: 105,728 MACs, 642 biases, 103.25 KiB', () => {
  const s = modelStats(byId.medium.layer_widths);
  assert.equal(s.macs, 7168 + 65536 + 32768 + 256);
  assert.equal(s.macs, 105728); assert.equal(s.biases, 642); assert.equal(s.parameters, 106370);
  assert.equal(s.int8WeightBytes / 1024, 103.25);
  assert.equal(s.fp32Bytes, 4 * 106370); assert.equal(s.int32BiasBytes, 4 * 642);
});
test('Large: 670,208 MACs, 1,794 biases, 654.5 KiB', () => {
  const s = modelStats(byId.large.layer_widths);
  assert.equal(s.macs, 14336 + 262144 * 2 + 131072 + 512);
  assert.equal(s.macs, 670208); assert.equal(s.biases, 1794); assert.equal(s.parameters, 672002);
  assert.equal(s.int8WeightBytes / 1024, 654.5);
});
test('SIMD alignment is judged on input widths only', () => {
  assert.equal(modelStats([28, 64, 2]).simdAligned, true);
  assert.equal(modelStats([30, 64, 2]).simdAligned, false);
  assert.equal(layerStats([30, 64, 2])[0].simdGroups, null);
  assert.equal(layerStats([28, 64, 2])[0].simdGroups, 7);
});
test('worst-case accumulator uses widest input and 16,384 per product', () => {
  const s = modelStats(byId.large.layer_widths);
  assert.equal(s.widestInput, 512); assert.equal(s.worstCaseSum, 512 * 16384);
  assert.ok(s.int32Share < 1);
});
test('invalid widths are rejected, never silently computed', () => {
  assert.throws(() => layerStats([28]));
  assert.throws(() => layerStats([28, 0, 2]));
  assert.throws(() => layerStats([28, 2.5, 2]));
  assert.throws(() => layerStats('28,64'));
});
test('share() returns null for unusable input, not zero', () => {
  assert.equal(share(10, 0), null); assert.equal(share(NaN, 5), null);
  assert.equal(share(524288, 1048576), 0.5);
});
test('displayQuantity never renders a missing value as zero', () => {
  for (const q of [null, undefined, { kind: 'missing', value: null, reason: 'x' }, { kind: 'measured', value: null }, { kind: 'measured', value: NaN }, { kind: 'bogus', value: 5 }]) {
    const d = displayQuantity(q);
    assert.equal(d.text, 'unavailable'); assert.equal(d.kind, 'missing');
  }
  assert.equal(displayQuantity({ kind: 'measured', value: 0, unit: 'cycles' }).text, '0'); // a real zero stays zero
  assert.equal(displayQuantity({ kind: 'reference', value: 12, unit: 'x' }, (v) => v.toFixed(2)).text, '12.00');
});

test('reference values match the pinned source figures', () => {
  const ref = JSON.parse(readFileSync(join(root, 'data', 'reference-mnist.json'), 'utf8'));
  const v = (id) => ref.entries.find((e) => e.id === id).quantity.value;
  assert.equal(v('cycles-scalar-w0'), 2583289); assert.equal(v('cycles-simd-w0'), 577451);
  assert.equal(v('cycles-scalar-w16'), 12744953); assert.equal(v('cycles-simd-w16'), 2981931);
  assert.equal(v('lut4-integration-increment'), v('lut4-core-with-unit') - v('lut4-core-without-unit'));
  assert.equal(v('ff-integration-increment'), v('ff-core-with-unit') - v('ff-core-without-unit'));
  assert.equal(v('dsp-integration-increment'), v('dsp-core-with-unit') - v('dsp-core-without-unit'));
  assert.equal(+(v('cycles-scalar-w0') / v('cycles-simd-w0')).toFixed(2), v('cycle-speedup-w0'));
  assert.equal(+(v('cycles-scalar-w16') / v('cycles-simd-w16')).toFixed(2), v('cycle-speedup-w16'));
  assert.ok(ref.entries.every((e) => e.quantity.kind !== 'measured'), 'no entry may claim to be measured by this project');
});

test('loader: unavailable datasets are never fetched; failures are reported, not thrown', async () => {
  const manifest = { datasets: [
    { id: 'a', title: 'A', contract: 'c', path: 'a.json', available: true },
    { id: 'b', title: 'B', contract: 'c', path: 'results/b.json', available: false },
    { id: 'c', title: 'C', contract: 'c', path: 'c.json', available: true },
  ] };
  const asked = [];
  const fetchImpl = async (url) => {
    const u = String(url); asked.push(u);
    if (u.endsWith('manifest.json')) return { ok: true, json: async () => manifest };
    if (u.endsWith('a.json')) return { ok: true, json: async () => ({ x: 1 }) };
    return { ok: false, status: 404, json: async () => ({}) };
  };
  const r = await loadAll({ base: new URL('https://example.org/repo/data/'), fetchImpl });
  assert.equal(r.datasets.a.state, STATES.LOADED);
  assert.equal(r.datasets.b.state, STATES.UNAVAILABLE); assert.equal(r.datasets.b.data, null);
  assert.equal(r.datasets.c.state, STATES.ERROR); assert.match(r.datasets.c.error, /404/);
  assert.ok(!asked.some((u) => u.includes('results/b.json')), 'unavailable file must not be requested');
  assert.ok(asked.every((u) => u.startsWith('https://example.org/repo/data/')), 'URLs keep the repository prefix');
});
test('loader: manifest failure is reported, not thrown', async () => {
  const r = await loadAll({ base: new URL('https://example.org/data/'), fetchImpl: async () => ({ ok: false, status: 500 }) });
  assert.match(r.manifestError, /500/); assert.deepEqual(r.datasets, {});
});
test('web assets are in sync with the README assets', () => {
  for (const f of ['pipeline.svg', 'scalar-vs-simd.svg']) {
    assert.equal(readFileSync(join(root, 'assets', f), 'utf8'), readFileSync(join(root, '..', 'assets', f), 'utf8'), f);
  }
});
