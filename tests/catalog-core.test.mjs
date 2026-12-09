import test from 'node:test';
import assert from 'node:assert/strict';

const core = await import('../site/catalog-core.mjs').catch(() => null);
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
