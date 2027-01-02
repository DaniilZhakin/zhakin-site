const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const catalog = JSON.parse(fs.readFileSync('data/site-index.json', 'utf8'));
const script = fs.readFileSync('assets/js/main.js', 'utf8');

test('site catalog has a valid schema and unique public-page records', () => {
  assert.equal(catalog.schema_version, '1.0');
  assert.equal(catalog.page_count, catalog.pages.length);
  assert.ok(catalog.pages.length > 0);
  const paths = catalog.pages.map(page => page.path);
  assert.equal(new Set(paths).size, paths.length);
});

test('catalog records use valid same-site paths and canonical URL paths', () => {
  for (const page of catalog.pages) {
    assert.equal(typeof page.path, 'string');
    assert.ok(page.path.startsWith('/') && !page.path.startsWith('//'), page.path);
    assert.ok(page.title, `missing title for ${page.path}`);
    assert.ok(page.section, `missing section for ${page.path}`);
    const url = new URL(page.url);
    assert.equal(url.origin, 'https://xn--80alhhq.xn--p1ai');
    assert.equal(url.pathname, page.path);
  }
});

test('JAK exposes an accessible search field and loads the catalogue locally', () => {
  assert.match(script, /id="zhakin-ai-catalog-search"/);
  assert.match(script, /aria-label="Поиск по страницам Жакин\.рф"/);
  assert.match(script, /min-height:44px/);
  assert.match(script, /fetch\('\/data\/site-index\.json'/);
  assert.match(script, /Local catalog search: the query stays in the browser/);
});

test('local search covers page titles, sections, and paths using Russian locale normalization', () => {
  assert.match(script, /\[page\.title, page\.section, page\.path\]/);
  assert.match(script, /haystack\.includes\(normalized\)/);
  assert.match(script, /toLocaleLowerCase\('ru'\)/);
});

test('search result links are built safely and restricted to same-origin paths', () => {
  assert.match(script, /document\.createElement\('a'\)/);
  assert.match(script, /title\.textContent = page\.title \|\| page\.path/);
  assert.match(script, /section\.textContent = page\.section/);
  assert.match(script, /target\.origin !== window\.location\.origin/);
  assert.match(script, /page\.path\.startsWith\('\/\/'\)/);
});

test('stale asynchronous searches cannot overwrite the latest query', () => {
  assert.match(script, /let catalogRequestId = 0/);
  assert.match(script, /const requestId = \+\+catalogRequestId/);
  assert.equal((script.match(/requestId !== catalogRequestId/g) || []).length, 2);
});

test('catalog failure leaves the existing JAK directory available', () => {
  assert.match(script, /Каталог временно недоступен/);
  assert.match(script, /zhakin-ai-directory/);
});
