import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

class Element {
  constructor() { this.children = []; this.textContent = ''; }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute() {}
  addEventListener(type, callback) { this[type] = callback; }
}

const ids = new Map(['condition', 'status', 'metrics', 'detail', 'reasons', 'interval', 'split', 'scores']
  .map(id => [id, new Element()]));
const node = id => ids.get(id);
globalThis.document = { getElementById: node, createElement: () => new Element() };
const report = JSON.parse(await readFile(new URL('../web/report.json', import.meta.url), 'utf8'));
globalThis.fetch = async path => {
  assert.equal(path, './report.json');
  return { ok: true, json: async () => report };
};
node('condition').value = 'all';
await import('../web/app.mjs');
assert.equal(node('condition').disabled, false);
assert.match(node('status').textContent, /702 edited\/clean row evaluations/);
assert.match(node('detail').textContent, /105 errors in 551 gated decisions/);
assert.deepEqual(node('metrics').children.map(metric => metric.children[1].textContent), ['20.5%', '19.1%', '78.5%']);
node('condition').value = 'missing-6';
node('condition').change();
assert.match(node('status').textContent, /117 held-out cases/);
assert.match(node('detail').textContent, /All outputs were withheld/);
assert.deepEqual(node('metrics').children.map(metric => metric.children[1].textContent), ['20.5%', 'Unavailable', '0.0%']);
console.log('Report loading and condition-change paths passed.');
