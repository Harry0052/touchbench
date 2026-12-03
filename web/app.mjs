const by = (id) => document.getElementById(id);
const pct = (n) => n === null ? 'Unavailable' : (n * 100).toFixed(1) + '%';
const signed = (n) => (n >= 0 ? '+' : '−') + Math.abs(n * 100).toFixed(1);
const idLabel = {
  all: 'All six conditions', clean: 'Clean recordings', bias: 'Added constant bias',
  drift: 'Added ramp', 'missing-2': 'Two omitted samples', 'missing-6': 'Six omitted samples', capped: 'Numerical cap',
};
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
}

try {
  const response = await fetch('./report.json');
  if (!response.ok) throw new Error('Benchmark report is unavailable');
  const data = await response.json();
  const { train, tune, holdout } = data.split;
  by('split').textContent = 'Whole UCI tasks, not rows, govern the split: ' +
    train.file.toUpperCase() + ' (' + train.cases + ') training, ' + tune.file.toUpperCase() + ' (' + tune.cases +
    ') threshold tuning, and ' + holdout.file.toUpperCase() + ' (' + holdout.cases + ') held out. No edited copy is used to fit the base model.';
  const { auc, averagePrecision, brier } = data.cleanScores;
  by('scores').textContent = 'Clean holdout scores: ROC AUC ' + auc.toFixed(3) + ', average precision ' +
    averagePrecision.toFixed(3) + ', Brier score ' + brier.toFixed(3) + '. The forced threshold calls ' + data.cleanScores.forcedFailureCalls + ' of ' + holdout.cases + ' clean cases failures; always calling failure would err ' + pct(data.cleanScores.alwaysFailureError) + '. High ranking scores do not establish a useful threshold or calibration on an unseen task.';
  by('condition').disabled = false;
  by('condition').addEventListener('change', () => render(data));
  render(data);
} catch {
  by('status').textContent = 'Benchmark data could not be loaded. No results are shown.';
}
