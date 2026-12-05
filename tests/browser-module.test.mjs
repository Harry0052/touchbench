import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

class Element {
  constructor() { this.children = []; this._text = ''; }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute() {}
  addEventListener(type, callback) { this[type] = callback; }
  set textContent(value) { this._text = String(value); this.children = []; }
  get textContent() {
    if (!this.children.length) return this._text;
    return this.children.map(child => typeof child === 'string' ? child : (child.textContent ?? '')).join('');
  }
}

const ids = ['condition', 'status', 'metrics', 'detail', 'reasons', 'interval', 'split', 'scores',
  'finding-lead', 'finding-stats', 'finding-source', 'strip', 'strip-note', 'compare'];
const nodes = new Map(ids.map(id => [id, new Element()]));
const node = id => nodes.get(id);
globalThis.document = {
  getElementById: node,
  createElement: () => new Element(),
  createElementNS: () => new Element(),
};
const report = JSON.parse(await readFile(new URL('../web/report.json', import.meta.url), 'utf8'));
globalThis.fetch = async path => {
  assert.equal(path, './report.json');
  return { ok: true, json: async () => report };
};
node('condition').value = 'all';
await import('../web/app.js');
assert.equal(node('condition').disabled, false);
assert.match(node('status').textContent, /702 edited\/clean row evaluations/);
assert.match(node('detail').textContent, /105 errors in 551 gated decisions/);
assert.deepEqual(node('metrics').children.map(metric => metric.children[1].textContent), ['20.5%', '19.1%', '78.5%']);
assert.match(node('finding-lead').textContent, /ROC AUC 0\.961/);
assert.match(node('finding-lead').textContent, /117 of 117/);
assert.match(node('finding-lead').textContent, /24 traces labelled normal/);
assert.match(node('finding-lead').textContent, /0\.509/);
assert.match(node('finding-source').textContent, /CC BY 4\.0/);
assert.match(node('finding-source').textContent, /doi:10\.24432\/C5M89N/);
assert.equal(node('finding-stats').children.length, 3);
assert.ok(node('strip').children.length >= 1);
assert.match(node('strip-note').textContent, /11 of 93/);
node('condition').value = 'missing-6';
node('condition').change();
assert.match(node('status').textContent, /117 held-out cases/);
assert.match(node('detail').textContent, /All outputs were withheld/);
assert.deepEqual(node('metrics').children.map(metric => metric.children[1].textContent), ['20.5%', 'Unavailable', '0.0%']);
console.log('Report loading and condition-change paths passed.');
