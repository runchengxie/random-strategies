import test from 'node:test';
import assert from 'node:assert/strict';

const core = await import('../site/catalog-core.mjs').catch(() => null);
await import('../site/theme.js').catch(() => null);
const entries = [
  {id:'first-v1', topic:'liquidity', stage:'protocol', title:{en:'Turnover', 'zh-CN':'换手率'}, summary:{en:'Five bins'}, question:{en:'Does it survive controls?'}},
  {id:'second-v1', topic:'fundamentals', stage:'data_readiness', title:{en:'Dividend'}, summary:{en:'Payments'}, question:{en:'What was known?'}}
];

test('locale selection falls back to English', () => {
  assert.ok(core, 'catalog core must load');
  assert.equal(core.normalizeLocale('fr'), 'en');
  assert.equal(core.normalizeLocale('zh-CN'), 'zh-CN');
});

test('missing translations use the English fact', () => {
  assert.ok(core, 'catalog core must load');
  assert.equal(core.localized(entries[1].title, 'zh-CN'), 'Dividend');
  assert.equal(core.localized(entries[0].title, 'zh-CN'), '换手率');
});

test('filters use stable topic and evidence identifiers', () => {
  assert.ok(core, 'catalog core must load');
  assert.deepEqual(core.filterEntries(entries, {topic:'liquidity', stage:'protocol'}).map(x=>x.id), ['first-v1']);
  assert.deepEqual(core.filterEntries(entries, {topic:'liquidity', stage:'data_readiness'}), []);
});

test('bilingual search preserves the original entry facts', () => {
  assert.ok(core, 'catalog core must load');
  const before = JSON.stringify(entries);
  assert.deepEqual(core.filterEntries(entries, {query:'换手率'}).map(x=>x.id), ['first-v1']);
  assert.deepEqual(core.filterEntries(entries, {query:'TURNOVER'}).map(x=>x.id), ['first-v1']);
  assert.equal(JSON.stringify(entries), before);
});

test('theme preferences normalize independently of entry facts', () => {
  assert.ok(globalThis.CatalogTheme, 'theme controller must load');
  assert.equal(globalThis.CatalogTheme.normalize('dark'), 'dark');
  assert.equal(globalThis.CatalogTheme.normalize('light'), 'light');
  assert.equal(globalThis.CatalogTheme.normalize('unexpected'), 'system');
  const before = JSON.stringify(entries);
  globalThis.CatalogTheme.apply('dark');
  assert.equal(JSON.stringify(entries), before);
});
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

test('saved theme applies before controls load and system clears override', () => {
  const handlers = {};
  const root = {dataset:{}, removeAttribute(key) { if (key === 'data-theme') delete this.dataset.theme; }};
  const control = {value:'', addEventListener(name, fn) { handlers[name] = fn; }};
  const saved = new Map([['catalog-theme','dark']]);
  const context = {document:{documentElement:root, addEventListener(name, fn) { handlers[name] = fn; }, getElementById() { return control; }}, localStorage:{getItem(key) { return saved.get(key); }, setItem(key,value) { saved.set(key,value); }}};
  vm.runInNewContext(readFileSync(new URL('../site/theme.js', import.meta.url), 'utf8'), context);
  assert.equal(root.dataset.theme, 'dark');
  handlers.DOMContentLoaded();
  assert.equal(control.value, 'dark');
  control.value = 'light'; handlers.change();
  assert.equal(root.dataset.theme, 'light');
  assert.equal(saved.get('catalog-theme'), 'light');
  control.value = 'system'; handlers.change();
  assert.equal(root.dataset.theme, undefined);
  assert.equal(saved.get('catalog-theme'), 'system');
});

test('theme works when browser storage is blocked', () => {
  const root = {dataset:{}, removeAttribute() {}};
  const context = {document:{documentElement:root, addEventListener() {}}, get localStorage() { throw new Error('blocked'); }};
  vm.runInNewContext(readFileSync(new URL('../site/theme.js', import.meta.url), 'utf8'), context);
  context.CatalogTheme.apply('dark');
  assert.equal(root.dataset.theme, 'dark');
});
