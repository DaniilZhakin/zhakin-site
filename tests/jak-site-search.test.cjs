const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const catalog = JSON.parse(fs.readFileSync('data/site-index.json', 'utf8'));
const script = fs.readFileSync('assets/js/main.js', 'utf8');

test('site catalog declares and contains the same number of unique public pages', () => {
  assert.equal(catalog.schema_version, '1.0');
  assert.equal(catalog.page_count, catalog.pages.length);
  assert.equal(catalog.pages.length, 68);
  const paths = catalog.pages.map(page => page.path);
  assert.equal(new Set(paths).size, paths.length);
});

test('every catalog record has a valid same-site path and matching canonical URL path', () => {
  for (const page of catalog.pages) {
    assert.equal(typeof page.path, 'string', 'page path must be a string');
    assert.ok(page.path.startsWith('/') && !page.path.startsWith('//'), page.path);
    assert.ok(page.title, `missing title for ${page.path}`);
    assert.ok(page.section, `missing section for ${page.path}`);
    const url = new URL(page.url);
    assert.equal(url.origin, 'https://xn--80alhhq.xn--p1ai');
    assert.equal(url.pathname, page.path);
  }
});

test('navigator loads the existing catalog and performs local title/section/path matching', () => {
  assert.match(script, /fetch\('\/data\/site-index\.json'/);
  assert.match(script, /\[page\.title, page\.section, page\.path\]/);
  assert.match(script, /haystack\.includes\(normalized\)/);
  assert.match(script, /toLocaleLowerCase\('ru'\)/);
});

test('search results are created safely and restricted to same-origin paths', () => {
  assert.match(script, /document\.createElement\('a'\)/);
  assert.match(script, /title\.textContent = page\.title \|\| page\.path/);
  assert.match(script, /section\.textContent = page\.section/);
  assert.match(script, /target\.origin !== window\.location\.origin/);
  assert.match(script, /!page\.path\.startsWith\('\/'\)/);
});

test('stale asynchronous searches cannot overwrite the latest query results', () => {
  assert.match(script, /let catalogRequestId = 0/);
  assert.match(script, /const requestId = \+\+catalogRequestId/);
  assert.equal((script.match(/requestId !== catalogRequestId/g) || []).length, 2);
});
