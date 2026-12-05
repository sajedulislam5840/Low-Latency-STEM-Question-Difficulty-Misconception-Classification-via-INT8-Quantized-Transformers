import { loadAll, displayQuantity, STATES } from './data-loader.js';
import { modelStats, share, fmtInt, fmtKiB, fmtPct, SIMD_LANES } from './model-calc.js';

const SVG_NS = 'http://www.w3.org/2000/svg';
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') e.className = v; else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
function s(tag, attrs = {}, ...kids) {
  const e = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined) e.setAttribute(k, v);
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
const badge = (kind) => h('span', { class: `badge badge-${kind}` }, kind === 'estimated' ? 'Estimate' : kind[0].toUpperCase() + kind.slice(1));
const td = (content, cls) => h('td', { class: cls }, content);
const clear = (e) => { while (e.firstChild) e.removeChild(e.firstChild); return e; };

const STATUS_LABEL = { complete: 'Complete', in_progress: 'In progress', awaiting_review: 'Awaiting owner review', pending: 'Pending' };
const STATUS_ICON = { complete: '✓', in_progress: '◐', awaiting_review: '⧖', pending: '○' };
const statusChip = (st) => h('span', { class: `status status-${st}` }, h('span', { class: 'status-ico', 'aria-hidden': 'true' }, STATUS_ICON[st] || '?'), STATUS_LABEL[st] || String(st));

/* ---- navigation ---------------------------------------------------- */
function initNav() {
  const nav = $('#sitenav');
  const btn = $('.menu-btn');
  const links = $$('a', nav);
  if (btn) {
    btn.hidden = false;
    const setOpen = (open) => {
      nav.classList.toggle('open', open);
      document.body.classList.toggle('nav-open', open);
      btn.setAttribute('aria-expanded', String(open));
    };
    btn.addEventListener('click', () => setOpen(btn.getAttribute('aria-expanded') !== 'true'));
    links.forEach((a) => a.addEventListener('click', () => setOpen(false)));
    document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); btn.focus(); } });
  }
  const targets = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      for (const en of entries) {
        if (!en.isIntersecting) continue;
        links.forEach((a) => a.removeAttribute('aria-current'));
        const a = links.find((l) => l.getAttribute('href') === '#' + en.target.id);
        if (a) a.setAttribute('aria-current', 'true');
      }
    }, { rootMargin: '-25% 0px -65% 0px' });
    targets.forEach((t) => io.observe(t));
  }
}

/* ---- status & timeline -------------------------------------------- */
function renderStatus(ds) {
  const tiles = $('#status-tiles');
  if (ds.state !== STATES.LOADED) {
    $('#status-headline').textContent = 'Status data could not be loaded, so no status is shown. See the warning at the top of the page.';
    return;
  }
  const st = ds.data;
  const subs = st.phases.flatMap((p) => p.subphases || []);
  const count = (x) => subs.filter((q) => q.status === x).length;
  const day = String(st.current_day).padStart(2, '0');
  const stat = (label, value, sub, cls) => h('div', { class: `stat ${cls || ''}` }, h('span', { class: 'stat-label' }, label), h('span', { class: 'stat-value mono' }, value), sub ? h('span', { class: 'stat-sub' }, sub) : null);
  clear(tiles).append(
    stat('Day', `${day} / 30`, 'set by the owner, not by the clock'),
    stat('Phases complete', st.progress ? `${st.progress.completed_phases} / ${st.progress.total_phases}` : `${st.phases.filter((p) => p.status === 'complete').length} / ${st.phases.length}`, st.progress ? `${st.progress.percent_of_phases}% of phases, not of effort` : 'counts phases, not effort', 'stat-complete'),
    stat('Sub-phases complete', `${count('complete')} / ${subs.length}`, 'only with recorded evidence'),
    stat('Awaiting owner review', String(count('awaiting_review')), 'work stops here until approved'),
    stat('Experiment results', 'none', 'no data, model or hardware result exists'),
  );
  $('#status-headline').textContent = st.headline;
  const doneN = st.phases.filter((p) => p.status === 'complete').length;
  const next = st.phases.find((p) => p.status !== 'complete');
  const nextTxt = next ? (next.status === 'in_progress' ? ` In progress: ${next.id}.` : ` Next: ${next.id}.`) : '';
  $('#nav-status').textContent = `Day ${day} of 30 · ${doneN} of ${st.phases.length} phases complete`;
  $('#hero-status').lastChild.textContent = `Day ${day} of 30. ${doneN} of ${st.phases.length} phases complete.${nextTxt} No experiment results exist yet.`;
}

function renderTimeline(ds) {
  const list = clear($('#phase-list'));
  const gantt = clear($('#gantt'));
  if (ds.state !== STATES.LOADED) {
    list.append(h('p', { class: 'notice notice-warn' }, 'Timeline data could not be loaded (data/project-status.json).'));
    return;
  }
  const st = ds.data;
  const phases = st.phases;
  const left = 215, top = 26, row = 28, W = 960, plot = W - left - 12, H = top + row * phases.length + 12;
  const x = (d) => left + (plot * d) / 30;
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Roadmap chart. Ten phases over 30 days with their recorded status.' });
  for (let d = 0; d <= 30; d += 5) {
    svg.append(s('line', { x1: x(d), x2: x(d), y1: top - 6, y2: H - 8, class: 'g-grid' }));
    svg.append(s('text', { x: x(d), y: 14, class: 'g-day' }, d === 0 ? '' : `D${d}`));
  }
  phases.forEach((p, i) => {
    const y = top + i * row;
    svg.append(s('text', { x: 6, y: y + 17, class: 'g-name' }, `${p.id} ${p.name.length > 24 ? p.name.slice(0, 23) + '…' : p.name}`));
    const bar = s('rect', { x: x(p.days.start - 1), y: y + 4, width: Math.max(2, x(p.days.end) - x(p.days.start - 1) - 2), height: row - 10, rx: 5, class: `g-bar-${p.status}` });
    bar.append(s('title', {}, `${p.id} ${p.name}: ${STATUS_LABEL[p.status]}, days ${p.days.start} to ${p.days.end}`));
    svg.append(bar);
  });
  const mx = x(st.current_day - 0.5);
  svg.append(s('line', { x1: mx, x2: mx, y1: top - 6, y2: H - 8, class: 'g-marker' }));
  svg.append(s('text', { x: mx, y: H - 0, class: 'g-marker-t' }, ''));
  gantt.append(svg);
  $('#gantt-note').textContent = `Day marker at day ${st.current_day}, maintained by the owner in data/project-status.json. Bar colour is the recorded status, never the calendar.`;

  phases.forEach((p) => {
    const subs = p.subphases || [];
    const det = h('details', { class: 'phase', open: p.status === 'in_progress' || p.status === 'awaiting_review' });
    det.append(h('summary', {}, h('span', { class: 'phase-id' }, p.id), h('span', { class: 'phase-name' }, p.name), statusChip(p.status), h('span', { class: 'phase-days' }, `days ${p.days.start}–${p.days.end}`)));
    const body = h('div', { class: 'phase-body' });
    if (p.evidence && p.evidence.length) body.append(h('ul', { class: 'evidence' }, p.evidence.map((e) => h('li', {}, e))));
    if (subs.length) {
      body.append(h('ul', { class: 'sp-list' }, subs.map((q) => h('li', {}, h('span', { class: 'sp-id' }, q.id), h('span', {}, q.name), statusChip(q.status),
        q.evidence && q.evidence.length ? h('ul', { class: 'evidence' }, q.evidence.map((e) => h('li', {}, e))) : null))));
    }
    det.append(body);
    list.append(det);
  });
  if (st.blockers && st.blockers.length) {
    list.append(h('div', { class: 'card' }, h('h3', {}, 'Open blockers and unknowns'), h('ul', { class: 'plain' }, st.blockers.map((b) => h('li', {}, b)))));
  }
}

/* ---- model explorer ------------------------------------------------ */
function drawNet(svg, widths) {
  clear(svg);
  const W = 640, H = 220, padX = 60, maxShow = 6;
  const n = widths.length;
  const xs = widths.map((_, i) => padX + ((W - 2 * padX) * i) / (n - 1));
  const shown = widths.map((w) => Math.min(w, maxShow));
  const ys = (k) => { const gap = 24; const total = (k - 1) * gap; return Array.from({ length: k }, (_, j) => 100 - total / 2 + j * gap); };
  for (let i = 0; i < n - 1; i++) for (const ya of ys(shown[i])) for (const yb of ys(shown[i + 1])) svg.append(s('line', { x1: xs[i], y1: ya, x2: xs[i + 1], y2: yb, class: 'net-edge' }));
  widths.forEach((w, i) => {
    const cls = i === 0 ? 'net-input' : i === n - 1 ? 'net-output' : 'net-node';
    ys(shown[i]).forEach((y) => svg.append(s('circle', { cx: xs[i], cy: y, r: 8, class: cls })));
    if (w > maxShow) svg.append(s('text', { x: xs[i], y: 100 + ((maxShow - 1) * 24) / 2 + 22, class: 'net-sub', 'text-anchor': 'middle' }, '⋮ shown 6 of ' + w));
    svg.append(s('text', { x: xs[i], y: 196, class: 'net-text', 'text-anchor': 'middle' }, String(w)));
    svg.append(s('text', { x: xs[i], y: 212, class: 'net-sub', 'text-anchor': 'middle' }, i === 0 ? 'input' : i === n - 1 ? 'output' : `hidden ${i}`));
  });
  svg.setAttribute('aria-label', `Network diagram: ${widths.join(' to ')}. Widths are exact, nodes are drawn schematically.`);
}

function renderModels(ds, qds) {
  const explorer = $('#explorer');
  if (ds.state !== STATES.LOADED) {
    clear(explorer).append(h('p', { class: 'notice notice-warn' }, 'Model configuration could not be loaded (data/model-configs.json), so nothing is calculated.'));
    return;
  }
  const cfg = ds.data;
  const region = cfg.ram_region_bytes;
  const models = cfg.models.map((m) => ({ ...m, st: modelStats(m.layer_widths) }));

  const show = (id) => {
    const m = models.find((q) => q.id === id) || models[0];
    $('#model-title').textContent = `${m.name} (${m.milestone})`;
    $('#model-shape').textContent = m.layer_widths.join(' → ');
    $('#model-milestone').textContent = m.milestone === 'mandatory' ? 'Mandatory milestone: this model must be completed.' : 'Extended milestone: attempted only if the schedule allows.';
    drawNet($('#net-diagram'), m.layer_widths);
    const t = m.st;
    const stat = (label, value, sub) => h('div', { class: 'stat' }, h('span', { class: 'stat-label' }, label), h('span', { class: 'stat-value mono' }, value), h('span', { class: 'stat-sub' }, sub));
    clear($('#model-stats')).append(
      stat('Parameters', fmtInt(t.parameters), `${fmtInt(t.weights)} weights + ${fmtInt(t.biases)} biases`),
      stat('MACs per inference', fmtInt(t.macs), 'one sample, weights only'),
      stat('INT8 weights', fmtKiB(t.int8WeightBytes), `${fmtInt(t.int8WeightBytes)} bytes`),
      stat('FP32 parameters', fmtKiB(t.fp32Bytes), `${fmtInt(t.fp32Bytes)} bytes`),
      stat('Of the 1 MiB region', fmtPct(share(t.int8WeightBytes, region), 2), 'INT8 weights only'),
      stat('SIMD input alignment', t.simdAligned ? 'multiple of 4' : 'not aligned', 'every layer input width'),
    );
    const tb = clear($('#layer-table tbody'));
    t.layers.forEach((l) => tb.append(h('tr', {}, td(`L${l.index}`), td(`${l.inputs} → ${l.outputs}`, 'num'), td(fmtInt(l.weights), 'num'), td(fmtInt(l.biases), 'num'), td(fmtInt(l.macs), 'num'), td(fmtInt(l.int8WeightBytes), 'num'), td(l.simdGroups === null ? 'not a multiple of 4' : String(l.simdGroups), 'num'))));
    clear($('#layer-table tfoot')).append(h('tr', {}, td('Total'), td(''), td(fmtInt(t.weights), 'num'), td(fmtInt(t.biases), 'num'), td(fmtInt(t.macs), 'num'), td(fmtInt(t.int8WeightBytes), 'num'), td('')));
  };

  const radios = $$('#model-picker input');
  radios.forEach((r) => { r.disabled = !models.some((m) => m.id === r.value); r.addEventListener('change', () => show(r.value)); });
  const chosen = radios.find((r) => r.checked && !r.disabled) || radios.find((r) => !r.disabled);
  if (chosen) { chosen.checked = true; show(chosen.value); }

  const cmp = clear($('#compare-table tbody'));
  models.forEach((m) => cmp.append(h('tr', {}, td(m.name), td(m.layer_widths.join(' → '), 'mono'), td(m.milestone), td(fmtInt(m.st.parameters), 'num'), td(fmtInt(m.st.macs), 'num'), td(`${fmtKiB(m.st.int8WeightBytes)} (${fmtInt(m.st.int8WeightBytes)} B)`, 'num'), td(fmtPct(share(m.st.int8WeightBytes, region), 2), 'num'))));

  // MACs bar chart on one linear scale
  const svg = clear($('#macs-chart'));
  const max = Math.max(...models.map((m) => m.st.macs));
  models.forEach((m, i) => {
    const y = 14 + i * 42, bw = 420, w = Math.max(2, (bw * m.st.macs) / max);
    svg.append(s('text', { x: 6, y: y + 20, class: 'bar-label' }, m.name));
    svg.append(s('rect', { x: 90, y, width: bw, height: 28, rx: 5, class: 'bar-bg' }));
    svg.append(s('rect', { x: 90, y, width: w, height: 28, rx: 5, class: 'bar-fill' }));
    svg.append(s('text', { x: 90 + bw + 10, y: y + 19, class: 'bar-val' }, `${fmtInt(m.st.macs)} MACs`));
  });

  // quantization derived table
  const qb = clear($('#quant-table tbody'));
  models.forEach((m) => {
    const t = m.st;
    qb.append(h('tr', {}, td(m.name), td(fmtKiB(t.fp32WeightBytes), 'num'), td(fmtKiB(t.int8WeightBytes), 'num'), td('4 : 1', 'num'), td(String(t.widestInput), 'num'), td(fmtInt(t.worstCaseSum), 'num'), td(fmtPct(t.int32Share, 2), 'num')));
  });
  void qds; void SIMD_LANES;
}

/* ---- reference block ---------------------------------------------- */
const METRIC = {
  cycles: 'Cycles', instructions: 'Instructions', cycle_speedup: 'Cycle speed-up', instruction_ratio: 'Instruction ratio',
  lut4: 'LUT4', flip_flops: 'Flip-flops', dsp_blocks: 'DSP blocks', fmax: 'Fmax (best seed)', fmax_penalty: 'Fmax penalty',
  latency: 'Latency', estimated_time_speedup: 'Time speed-up',
};
const SUBJECT = {
  scalar_unrolled: 'Scalar, unrolled', simd_unrolled: 'SIMD, unrolled', simd_vs_scalar_unrolled: 'SIMD vs scalar',
  unit_alone: 'SIMD unit alone', core_without_unit: 'Core without unit', core_with_unit: 'Core with unit',
  integration_increment: 'Integration increment', core_with_unit_vs_without: 'With vs without unit',
};
const GROUPS = [
  ['Performance (reference, cycle-accurate simulation)', ['cycles', 'instructions', 'cycle_speedup', 'instruction_ratio']],
  ['Resources (reference, synthesis)', ['lut4', 'flip_flops', 'dsp_blocks']],
  ['Timing and estimated time (reference)', ['fmax', 'fmax_penalty', 'latency', 'estimated_time_speedup']],
];
const refFmt = (metric) => (v) => (metric === 'fmax' ? v.toFixed(1) : metric.includes('speedup') || metric.includes('ratio') ? v.toFixed(2) : metric === 'latency' ? v.toFixed(1) : fmtInt(v));

function renderReference(ds) {
  const box = clear($('#ref-tables'));
  if (ds.state !== STATES.LOADED) {
    box.append(h('p', { class: 'notice notice-warn' }, 'Reference data could not be loaded (data/reference-mnist.json), so no reference figure is shown.'));
    return;
  }
  const d = ds.data;
  $('#ref-workload').textContent = d.workload;
  const src = d.reference_source;
  if (src) {
    const src_el = $('#ref-source');
    clear(src_el).append('Source: ', h('a', { href: `${src.repository}/tree/${src.commit}` }, `${src.repository.replace('https://github.com/', '')} at commit ${src.commit}`), `, ${src.document}. Quoted, not re-run here.`);
  }
  GROUPS.forEach(([title, metrics]) => {
    const rows = d.entries.filter((e) => metrics.includes(e.metric));
    if (!rows.length) return;
    box.append(h('h4', { class: 'ref-group' }, title));
    const tb = h('tbody');
    rows.forEach((e) => {
      const q = displayQuantity(e.quantity, refFmt(e.metric));
      const note = e.quantity.kind === 'derived' ? `Derived here: ${e.quantity.formula}` : e.quantity.kind === 'estimated' ? `Estimate: ${e.quantity.basis}` : e.quantity.source ? e.quantity.source.document : '';
      tb.append(h('tr', {}, td(METRIC[e.metric] || e.metric), td(SUBJECT[e.subject] || e.subject), td(e.wait_states === null || e.wait_states === undefined ? 'n/a' : `${e.wait_states}`, 'num'),
        h('td', { class: q.kind === 'missing' ? 'num cell-missing' : 'num' }, `${q.text}${q.unit ? ' ' + q.unit : ''}`, badge(q.kind)), td(note)));
    });
    box.append(h('div', { class: 'table-wrap', tabindex: '0', role: 'region', 'aria-label': title }, h('table', {},
      h('thead', {}, h('tr', {}, ['Metric', 'Configuration', 'Wait states', 'Value', 'Basis'].map((c) => h('th', { scope: 'col' }, c)))), tb)));
  });
  box.append(h('p', { class: 'muted' }, 'Fmax comes from place and route of the reference project and varies with the tool seed; the best of three seeds is quoted. Estimated times use that Fmax and model no memory system.'));
}

/* ---- data table + slot states ------------------------------------- */
function renderData(result) {
  const tb = clear($('#data-table tbody'));
  const warn = $('#data-warning');
  if (result.manifestError) {
    warn.hidden = false;
    warn.textContent = `Data manifest could not be loaded (${result.manifestError}). Open this page through a web server (for example python3 -m http.server in the web folder), not from a file. Sections that depend on data show an unavailable state.`;
    tb.append(h('tr', {}, h('td', { colspan: '4' }, 'Manifest unavailable.')));
    return;
  }
  const label = { loaded: 'Loaded', unavailable: 'Not produced yet', error: 'Failed to load' };
  const failed = [];
  Object.values(result.datasets).forEach((d) => {
    if (d.state === STATES.ERROR) failed.push(`${d.title}: ${d.error}`);
    tb.append(h('tr', {}, td(d.title), td(h('code', {}, d.contract)), td(d.state === STATES.ERROR ? `${label.error}: ${d.error}` : label[d.state]), td(d.producer || '')));
  });
  if (failed.length) { warn.hidden = false; warn.textContent = `Some data files failed to load, and the sections that need them show an unavailable state instead of numbers. ${failed.join(' | ')}`; }
}

function renderSlotStates(result) {
  $$('.slot-state').forEach((p) => {
    const d = result.datasets[p.dataset.stateFor];
    if (!result.manifest) p.textContent = 'State: manifest unavailable';
    else if (!d) p.textContent = 'State: no data contract declared';
    else if (d.state === STATES.UNAVAILABLE) p.textContent = `State: not produced yet (producer ${d.producer})`;
    else if (d.state === STATES.ERROR) p.textContent = `State: failed to load (${d.error})`;
    else p.textContent = 'State: loaded';
  });
}

/* ---- boot ---------------------------------------------------------- */
async function main() {
  initNav();
  $$('form.playground').forEach((f) => f.addEventListener('submit', (ev) => ev.preventDefault()));
  let result;
  try { result = await loadAll(); } catch (err) { result = { manifest: null, manifestError: String(err.message || err), datasets: {} }; }
  const get = (id) => result.datasets[id] || { state: STATES.UNAVAILABLE, data: null };
  renderData(result);
  renderSlotStates(result);
  renderStatus(get('project_status'));
  renderTimeline(get('project_status'));
  renderModels(get('model_architectures'), get('quantization_results'));
  renderReference(get('hardware_reference'));
  document.documentElement.dataset.ready = 'true';
}
main().catch((err) => {
  const warn = $('#data-warning');
  if (warn) { warn.hidden = false; warn.textContent = `The page script failed: ${err.message}`; }
  console.error(err);
});
