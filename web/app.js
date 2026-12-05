const by = (id) => document.getElementById(id);
const pct = (n) => n === null ? 'Unavailable' : (n * 100).toFixed(1) + '%';
const signed = (n) => (n >= 0 ? '+' : '−') + Math.abs(n * 100).toFixed(1);
const idLabel = {
  all: 'All six conditions', clean: 'Clean recordings', bias: 'Added constant bias',
  drift: 'Added ramp', 'missing-2': 'Two omitted samples', 'missing-6': 'Six omitted samples', capped: 'Numerical cap',
};
const BIN = 0.05;

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.setAttribute('class', className);
  if (text !== undefined) node.textContent = text;
  return node;
}

function metric(name, value) {
  const wrapper = document.createElement('div');
  wrapper.className = 'metric';
  const label = document.createElement('span');
  const amount = document.createElement('strong');
  label.textContent = name;
  amount.textContent = pct(value);
  wrapper.append(label, amount);
  if (value !== null) {
    const meter = document.createElement('meter');
    meter.max = 1;
    meter.value = value;
    meter.setAttribute('aria-label', name);
    wrapper.append(meter);
  }
  return wrapper;
}
const range = (values) => values ? pct(values[0]) + ' to ' + pct(values[1]) : 'unavailable';

function stat(value, label) {
  const wrapper = el('div', 'stat');
  wrapper.append(el('strong', '', value), el('span', '', label));
  return wrapper;
}

function fillFinding(data, cases) {
  const normals = cases.filter(item => !item.failure);
  const missed = normals.filter(item => item.score >= 0.5).length;
  const n = data.split.holdout.cases;
  const calls = data.cleanScores.forcedFailureCalls;
  const auc = data.cleanScores.auc.toFixed(3);
  const floor = data.combined.scoreMin.toFixed(3);
  by('finding-lead').textContent = `ROC AUC ${auc}. The 0.5 threshold calls ${calls} of ${n} clean holdout traces failures, including all ${normals.length} traces labelled normal. The same call holds under every record edit: the lowest score anywhere in the six conditions is ${floor}.`;
  by('finding-stats').replaceChildren(
    stat(auc, 'ROC AUC on clean LP4'),
    stat(`${calls} / ${n}`, 'traces called failure'),
    stat(`${missed} / ${normals.length}`, 'normal traces called failure'),
  );
  const source = by('finding-source');
  source.replaceChildren(
    'Source: Luis Lopes and Luis Camarinha-Matos, Robot Execution Failures, UCI Machine Learning Repository, ',
  );
  const licence = el('a', '', 'CC BY 4.0');
  licence.href = 'https://creativecommons.org/licenses/by/4.0/';
  const doi = el('a', '', 'doi:10.24432/C5M89N');
  doi.href = 'https://doi.org/10.24432/C5M89N';
  source.append(licence, '. ', doi, `. LP4 approach to release, Fz channel, ${n} cases.`);
}

function paintStrip(cases) {
  const normals = cases.filter(item => !item.failure);
  const failures = cases.filter(item => item.failure);
  const maxNormal = Math.max(...normals.map(item => item.score));
  const below = failures.filter(item => item.score < maxNormal).length;
  const minScore = Math.min(...cases.map(item => item.score));
  const note = `Bin width 0.05. Every clean score is at least ${minScore.toFixed(3)}, so the bins below 0.50 are empty. ${below} of ${failures.length} failure traces score below the highest normal (${maxNormal.toFixed(3)}).`;
  by('strip-note').textContent = note;

  const bins = Array.from({ length: Math.round(1 / BIN) }, (_, index) => ({
    lo: index * BIN, normal: 0, failure: 0,
  }));
  for (const item of cases) {
    const index = Math.min(bins.length - 1, Math.floor(item.score / BIN));
    bins[index][item.failure ? 'failure' : 'normal'] += 1;
  }
  const peak = Math.max(1, ...bins.map(bin => Math.max(bin.normal, bin.failure)));
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('class', 'score-chart');
  svg.setAttribute('viewBox', '0 0 640 220');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', note);
  const plotX = 0;
  const plotW = 640;
  const mid = 104;
  const binW = plotW / bins.length;
  const barH = (count) => (count === 0 ? 0 : Math.max(3, (count / peak) * 96));
  bins.forEach((bin, index) => {
    const x = plotX + index * binW;
    if (index < 10) {
      const shade = document.createElementNS(ns, 'rect');
      shade.setAttribute('x', x);
      shade.setAttribute('y', 4);
      shade.setAttribute('width', binW);
      shade.setAttribute('height', 208);
      shade.setAttribute('fill', '#f3efe8');
      svg.append(shade);
    }
    const label = `${bin.lo.toFixed(2)} to ${(bin.lo + BIN).toFixed(2)}: ${bin.normal} normal, ${bin.failure} failure`;
    const addBar = (count, fill, upward) => {
      const height = barH(count);
      if (!height) return;
      const rect = document.createElementNS(ns, 'rect');
      rect.setAttribute('x', x + 1.2);
      rect.setAttribute('width', Math.max(1, binW - 2.4));
      rect.setAttribute('height', height);
      rect.setAttribute('y', upward ? mid - height : mid);
      rect.setAttribute('fill', fill);
      const title = document.createElementNS(ns, 'title');
      title.textContent = label;
      rect.append(title);
      svg.append(rect);
    };
    addBar(bin.normal, '#1d6b52', true);
    addBar(bin.failure, '#8f3d32', false);
  });
  const axisLine = document.createElementNS(ns, 'line');
  axisLine.setAttribute('x1', 0);
  axisLine.setAttribute('x2', 640);
  axisLine.setAttribute('y1', mid);
  axisLine.setAttribute('y2', mid);
  axisLine.setAttribute('stroke', '#1c1917');
  axisLine.setAttribute('stroke-width', '1');
  svg.append(axisLine);
  const threshold = document.createElementNS(ns, 'line');
  threshold.setAttribute('x1', plotX + 10 * binW);
  threshold.setAttribute('x2', plotX + 10 * binW);
  threshold.setAttribute('y1', 4);
  threshold.setAttribute('y2', 212);
  threshold.setAttribute('stroke', '#1c1917');
  threshold.setAttribute('stroke-width', '1.5');
  svg.append(threshold);
  const axis = el('div', 'axis');
  axis.append(el('span', '', '0.00'), el('span', '', '0.50 threshold'), el('span', '', '1.00'));
  const inner = el('div', 'figure-inner');
  inner.append(svg, axis);

  const table = el('table');
  const caption = el('caption', '', 'Clean LP4 scores in bins of 0.05.');
  table.append(caption);
  const head = el('tr');
  for (const name of ['Bin', 'Normal', 'Failure']) {
    head.append(el('th', '', name));
  }
  const thead = el('thead');
  thead.append(head);
  const body = el('tbody');
  for (const bin of bins) {
    const row = el('tr');
    row.append(
      el('td', '', `${bin.lo.toFixed(2)}–${(bin.lo + BIN).toFixed(2)}`),
      el('td', '', String(bin.normal)),
      el('td', '', String(bin.failure)),
    );
    body.append(row);
  }
  table.append(thead, body);
  const details = el('details');
  details.append(el('summary', '', 'Bin counts'), table);
  by('strip').replaceChildren(inner, details);
}

function paintTable(data, selected) {
  const table = el('table');
  table.append(el('caption', '', 'Held-out LP4 under each record edit. Forced error counts every trace. Gated error counts only traces the gate keeps.'));
  const head = el('tr');
  for (const name of ['Condition', 'Cases', 'Forced errors', 'Gated errors', 'Coverage', 'Score range']) {
    const cell = el('th', '', name);
    cell.setAttribute('scope', 'col');
    head.append(cell);
  }
  const thead = el('thead');
  thead.append(head);
  const body = el('tbody');
  for (const key of ['all', ...Object.keys(data.edits)]) {
    const stats = key === 'all' ? data.combined : data.edits[key];
    const row = el('tr');
    if (key === selected) row.setAttribute('aria-selected', 'true');
    const label = el('th', '', idLabel[key]);
    label.setAttribute('scope', 'row');
    const gated = stats.decided ? `${stats.gatedErrors} / ${stats.decided}` : 'withheld';
    row.append(
      label,
      el('td', '', String(stats.n)),
      el('td', '', `${stats.forcedErrors} / ${stats.n}`),
      el('td', '', gated),
      el('td', '', pct(stats.coverage)),
      el('td', '', `${stats.scoreMin.toFixed(3)}–${stats.scoreMax.toFixed(3)}`),
    );
    body.append(row);
  }
  table.append(thead, body);
  by('compare').replaceChildren(table);
}

function render(data) {
  const selected = by('condition').value;
  const stats = selected === 'all' ? data.combined : data.edits[selected];
  const copies = selected === 'all' ? 'edited/clean row evaluations' : 'held-out cases';
  by('status').textContent = idLabel[selected] + ': ' + stats.n + ' ' + copies + '.';
  by('metrics').replaceChildren(
    metric('Forced error (all rows)', stats.forcedError),
    metric('Gated error (retained rows)', stats.gatedError),
    metric('Gate coverage', stats.coverage),
  );
  const forced = stats.forcedErrors + ' errors in ' + stats.n + ' forced decisions.';
  by('detail').textContent = forced + ' ' + (stats.decided ?
    stats.gatedErrors + ' errors in ' + stats.decided + ' gated decisions.' :
    'All outputs were withheld; no conditional error can be computed.');
  const reasons = Object.entries(stats.reasons).map(([reason, n]) => reason + ' (' + n + ')');
  by('reasons').textContent = reasons.length ? 'Withheld: ' + reasons.join(', ') + '.' : 'No outputs withheld.';
  by('interval').textContent = '95% intervals: forced error ' + range(stats.intervals.forced) +
    '; gated error ' + range(stats.intervals.gated) + '; coverage ' + range(stats.intervals.coverage) + '.' +
    (stats.intervals.difference ? ' Difference (gated minus forced): ' +
      stats.intervals.difference.map(signed).join(' to ') + ' percentage points, on different decision populations.' : '');
  paintTable(data, selected);
}

try {
  const response = await fetch('./report.json');
  if (!response.ok) throw new Error('Benchmark report is unavailable');
  const data = await response.json();
  if (!Array.isArray(data.cleanCases) || data.cleanCases.length === 0) {
    throw new Error('Clean holdout scores are missing from the report');
  }
  const { train, tune, holdout } = data.split;
  by('split').textContent = 'Whole UCI tasks, not rows, govern the split: ' +
    train.file.toUpperCase() + ' (' + train.cases + ') training, ' + tune.file.toUpperCase() + ' (' + tune.cases +
    ') threshold tuning, and ' + holdout.file.toUpperCase() + ' (' + holdout.cases + ') held out. No edited copy is used to fit the base model.';
  const { auc, averagePrecision, brier } = data.cleanScores;
  by('scores').textContent = 'Clean holdout scores: ROC AUC ' + auc.toFixed(3) + ', average precision ' +
    averagePrecision.toFixed(3) + ', Brier score ' + brier.toFixed(3) + '. The forced threshold calls ' + data.cleanScores.forcedFailureCalls + ' of ' + holdout.cases + ' clean cases failures; always calling failure would err ' + pct(data.cleanScores.alwaysFailureError) + '. High ranking scores do not establish a useful threshold or calibration on an unseen task. Across the six conditions the lowest score is ' + data.combined.scoreMin.toFixed(3) + ', still above 0.5.';
  fillFinding(data, data.cleanCases);
  paintStrip(data.cleanCases);
  by('condition').disabled = false;
  by('condition').addEventListener('change', () => render(data));
  render(data);
} catch {
  by('status').textContent = 'Benchmark data could not be loaded. No results are shown.';
  if (by('finding-lead')) by('finding-lead').textContent = 'Benchmark data could not be loaded. No results are shown.';
}
