// Static checks of the dataset explorer and the project status (P1-A, Push 04).
// Run: node --test "tests/web/*.test.mjs"   (no dependencies, no network, no dataset)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const repo = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const html = readFileSync(join(repo, 'web', 'index.html'), 'utf8');
const status = JSON.parse(readFileSync(join(repo, 'web', 'data', 'project-status.json'), 'utf8'));
const manifest = JSON.parse(readFileSync(join(repo, 'web', 'data', 'manifest.json'), 'utf8'));
const schema = JSON.parse(readFileSync(join(repo, 'schemas', 'higgs-feature-schema.json'), 'utf8'));

const sectionStart = html.indexOf('<section id="dataset"');
const section = html.slice(sectionStart, html.indexOf('</section>', sectionStart));
const text = section.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const fact = (dt) => {
  const m = section.match(new RegExp(`<dt>${dt}</dt><dd[^>]*>(.*?)</dd>`));
  assert.ok(m, `fact "${dt}" is present`);
  return m[1];
};
const row = (tableId, label) => {
  const t = section.slice(section.indexOf(`id="${tableId}"`));
  const m = t.match(new RegExp(`<tr><td>${label}</td>(.*?)</tr>`));
  assert.ok(m, `row "${label}" in #${tableId}`);
  return m[1];
};
const num = (s) => Number(s.replace(/<[^>]+>/g, '').replace(/[^0-9]/g, ''));
const GH_DOCS = 'https://github.com/sajedulislam5840/riscv-int8-benchmark/blob/main/docs/';

test('the dataset section exists and replaces the outdated provenance sentence', () => {
  assert.ok(sectionStart > 0);
  assert.doesNotMatch(html, /provenance has not been verified/);
  assert.match(text, /provenance, licence and column schema have been verified from the published sources/);
});

test('download, statistics and preprocessing are still reported as not done', () => {
  assert.match(text, /HIGGS is the selected research dataset/);
  assert.doesNotMatch(text, /The study uses HIGGS/);
  assert.match(text, /The dataset has not been downloaded and has not been used in any experiment/);
  assert.match(text, /no dataset statistic has been measured/);
  assert.match(text, /no preprocessing has been run/);
  assert.match(fact('Download'), /badge-pending/);
});

test('verified identifiers: name, UCI ID, DOI, licence', () => {
  assert.equal(fact('Dataset'), 'HIGGS');
  assert.equal(fact('UCI ID'), '280');
  assert.match(fact('DOI'), /href="https:\/\/doi\.org\/10\.24432\/C5V312">10\.24432\/C5V312</);
  assert.match(fact('Licence'), /CC BY 4\.0/);
});

test('counts are labelled source-reported and agree with the feature schema', () => {
  for (const dt of ['Samples', 'Input features', 'Feature groups']) {
    assert.match(fact(dt), /badge-reference">Source-reported</, `${dt} is labelled Source-reported`);
    assert.doesNotMatch(fact(dt), /badge-measured/);
  }
  assert.equal(num(fact('Samples')), 11000000);
  assert.equal(num(fact('Input features')), schema.counts.features);
  const g = fact('Feature groups').match(/(\d+) low-level \+ (\d+) high-level/);
  assert.ok(g);
  assert.equal(Number(g[1]), schema.counts.low_level_features);
  assert.equal(Number(g[2]), schema.counts.high_level_features);
  assert.equal(Number(g[1]) + Number(g[2]), schema.counts.features);
  assert.match(text, /Counts are as reported by the source, not measured here/);
});

test('label mapping matches the schema: 1 = signal, 0 = background', () => {
  assert.equal(fact('Label'), '1 = signal, 0 = background');
  const byValue = Object.fromEntries(schema.label.values.map((v) => [v.value, v.meaning]));
  assert.match(byValue[1], /^signal/);
  assert.match(byValue[0], /^background/);
  assert.match(fact('Classes'), /Signal and background/);
});

test('source links point at UCI, the dataset DOI and the paper DOI', () => {
  for (const url of ['https://archive.ics.uci.edu/dataset/280/higgs', 'https://doi.org/10.24432/C5V312', 'https://doi.org/10.1038/ncomms5308']) {
    assert.ok(section.includes(`href="${url}"`), url);
  }
});

test('documentation links are absolute GitHub URLs to files that exist (Pages publishes only web/)', () => {
  for (const doc of ['DATASET.md', 'FEATURE_SCHEMA.md', 'DATA_PARTITION_AND_RESOURCES.md']) {
    assert.ok(section.includes(`href="${GH_DOCS}${doc}"`), doc);
    assert.ok(existsSync(join(repo, 'docs', doc)), `docs/${doc} exists`);
  }
  assert.doesNotMatch(html, /href="(\.\.\/|\/)?docs\//, 'no relative link to docs/, which is not deployed');
});

test('partition is labelled provisional and its arithmetic is consistent', () => {
  assert.ok(section.includes('Provisional — final protocol pending P1-D.'));
  assert.match(section, /Proposed partition <span class="badge badge-planned">Provisional<\/span>/);
  const train = num(row('partition-table', 'Training').split('</td>')[0]);
  const val = num(row('partition-table', 'Validation').split('</td>')[0]);
  const testRows = num(row('partition-table', 'Official test').split('</td>')[0]);
  assert.deepEqual([train, val, testRows], [10000000, 500000, 500000]);
  assert.equal(train + val + testRows, 11000000);
  assert.match(row('partition-table', 'Official test'), /Rows 10,500,000 to 10,999,999/);
  assert.equal(11000000 - 500000, 10500000);
  assert.match(text, /UCI reserves the last 500,000 examples as the test set/);
  assert.match(text, /Validation selection has not been finalized/);
  assert.match(text, /Whether to stratify is not decided/);
  assert.match(text, /P1-A downloads the file after owner approval; P1-D inspects class balance and feature means only within the 10,500,000 development rows, in 21 predefined blocks against thresholds fixed in advance, then freezes the validation protocol; P1-E implements that protocol without reopening it/);
  assert.match(text, /The last 500,000 rows stay sealed until final model evaluation: none of their labels or feature statistics is used to choose the validation method, stratification or seed/);
  assert.doesNotMatch(text, /across it and then fixes the split/);
  assert.doesNotMatch(text, /P1-E first inspects/, 'P1-E depends on P1-D in ROADMAP.md, so it cannot feed the P1-D decision');
  assert.match(text, /No training, validation or test file has been created/);
});

test('storage figures are derived or estimated, never measured, and the arithmetic holds', () => {
  const f32 = row('storage-table', 'Float32 features, all rows');
  const f32l = row('storage-table', 'Float32 features \\+ labels, all rows');
  const csv = row('storage-table', 'Decompressed CSV');
  assert.match(f32, /1\.232&nbsp;GB<\/td><td><span class="badge badge-derived">Derived<\/span> 11,000,000 × 28 × 4 bytes/);
  assert.match(f32l, /1\.276&nbsp;GB<\/td><td><span class="badge badge-derived">Derived<\/span> 11,000,000 × 29 × 4 bytes/);
  assert.match(csv, /2\.87–8\.61&nbsp;GB<\/td><td><span class="badge badge-estimated">Estimate<\/span>/);
  assert.equal((11000000 * 28 * 4) / 1e9, 1.232);
  assert.equal((11000000 * 29 * 4) / 1e9, 1.276);
  assert.equal(Math.round((11000000 * (29 * 8 + 29)) / 1e7) / 100, 2.87);
  assert.equal(Math.round((11000000 * (29 * 26 + 29)) / 1e7) / 100, 8.61);
  assert.doesNotMatch(section, /badge-measured/);
});

test('dataset result slots stay empty and the statistics file stays unavailable', () => {
  assert.equal((section.match(/data-dataset="dataset_statistics"/g) || []).length, 3);
  assert.equal((section.match(/>No data yet</g) || []).length, 2);
  assert.match(section, /No preprocessing has been run\./);
  assert.doesNotMatch(section, /<svg|<canvas|<img/);
  const entry = manifest.datasets.find((d) => d.id === 'dataset_statistics');
  assert.equal(entry.available, false);
  assert.equal(existsSync(join(repo, 'web', 'data', 'results')), false);
  for (const d of manifest.datasets.filter((x) => x.path.startsWith('results/'))) assert.equal(d.available, false, d.id);
});

test('status: P0 complete, P1 and P1-A in progress, nothing later complete, progress counts phases', () => {
  const ph = Object.fromEntries(status.phases.map((p) => [p.id, p]));
  assert.equal(ph.P0.status, 'complete');
  assert.equal(ph.P1.status, 'in_progress');
  const sub = Object.fromEntries(ph.P1.subphases.map((q) => [q.id, q]));
  assert.equal(sub['P1-A'].status, 'in_progress');
  for (const id of ['P1-B', 'P1-C', 'P1-D', 'P1-E']) assert.equal(sub[id].status, 'pending', id);
  for (const p of status.phases.slice(2)) {
    assert.equal(p.status, 'pending', p.id);
    for (const q of p.subphases || []) assert.equal(q.status, 'pending', q.id);
  }
  assert.deepEqual([status.progress.completed_phases, status.progress.total_phases, status.progress.percent_of_phases], [1, 10, 10]);
  assert.match(status.headline, /P1 \(dataset and environment verification\) is in progress/);
  assert.match(status.headline, /No dataset has been downloaded/);
  assert.doesNotMatch(status.headline, /Next: P1/);
});

test('no third-party resource is loaded by the page', () => {
  const loaded = [...html.matchAll(/<(?:script|link|img|iframe|source)\b[^>]*\b(?:src|href)="([^"]+)"/g)].map((m) => m[1]);
  assert.ok(loaded.length > 0);
  for (const u of loaded) assert.ok(!/^(https?:)?\/\//.test(u), `resource ${u} is local`);
  assert.match(html, /Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'/);
});

test('outbound links go only to allowed hosts', () => {
  const hrefs = [...html.matchAll(/<a\b[^>]*href="(https?:[^"]+)"/g)].map((m) => m[1]);
  const allowed = [/^https:\/\/github\.com\/sajedulislam5840\//, /^https:\/\/sajedulislam5840\.github\.io\//, /^https:\/\/archive\.ics\.uci\.edu\//, /^https:\/\/doi\.org\//, /^https:\/\/creativecommons\.org\/licenses\/by\/4\.0\/$/];
  for (const h of hrefs) assert.ok(allowed.some((r) => r.test(h)), h);
});
