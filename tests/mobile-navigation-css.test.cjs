const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const css = fs.readFileSync('assets/css/style.css', 'utf8');
const responsiveTablesCss = fs.readFileSync('assets/css/responsive-article-tables.css', 'utf8');
const start = css.indexOf('@media (min-width:701px) and (max-width:1000px)');
assert.notEqual(start, -1, 'tablet navigation media query must exist');
const end = css.indexOf('\n}', start);
assert.notEqual(end, -1, 'tablet navigation media query must close');
const tablet = css.slice(start, end + 2);

test('tablet navigation supports dynamic viewport height with a legacy fallback', () => {
  const fallback = tablet.indexOf('max-height:calc(100vh - 130px)');
  const dynamic = tablet.indexOf('max-height:calc(100dvh - 130px)');
  assert.notEqual(fallback, -1, '100vh fallback is required');
  assert.ok(dynamic > fallback, '100dvh must override the 100vh fallback');
});

test('tablet navigation contains overscroll and enables iOS momentum scrolling', () => {
  assert.match(tablet, /overscroll-behavior:\s*contain\s*;/);
  assert.match(tablet, /-webkit-overflow-scrolling:\s*touch\s*;/);
  assert.match(tablet, /overflow-y:\s*auto\s*;/);
});

test('tablet navigation respects the bottom safe area', () => {
  assert.match(tablet, /padding:\s*24px\s+24px\s+calc\(24px\s*\+\s*env\(safe-area-inset-bottom,\s*0px\)\)\s*;/);
});

test('tablet navigation remains hidden until activated', () => {
  assert.match(tablet, /\.main-navigation\s*\{[\s\S]*?display:\s*none\s*;/);
  assert.match(tablet, /\.main-navigation\.active\s*\{\s*display:\s*flex\s*;/);
});

test('mobile article tables scroll inside the viewport and preserve column readability', () => {
  const start = responsiveTablesCss.lastIndexOf('/* Responsive analytical tables:');
  assert.notEqual(start, -1, 'responsive article table rules must exist');
  const mobileTables = responsiveTablesCss.slice(start);
  assert.match(mobileTables, /table\s*\{[\s\S]*?display:\s*block\s*;/);
  assert.match(mobileTables, /width:\s*100%\s*;/);
  assert.match(mobileTables, /max-width:\s*100%\s*;/);
  assert.match(mobileTables, /overflow-x:\s*auto\s*;/);
  assert.match(mobileTables, /-webkit-overflow-scrolling:\s*touch\s*;/);
  assert.match(mobileTables, /table th,[\s\S]*?white-space:\s*nowrap\s*;/);
  assert.match(mobileTables, /overflow-wrap:\s*anywhere\s*;/);
});

test('wide publication tables are keyboard focusable and named', () => {
  const pages = [
    'publications/ai-markets-valuation.html',
    'publications/digital-sovereignty-satellite-networks.html',
    'publications/food-infrastructure.html',
    'publications/future-without-money.html',
    'publications/global-dependence-map.html',
    'publications/global-economy-after-sanctions.html',
    'publications/machiavelli-to-hobbes-state-security.html',
    'publications/platform-economy-infrastructure.html',
    'publications/price-discovery.html',
    'publications/system-workability.html'
  ];
  for (const page of pages) {
    const html = fs.readFileSync(page, 'utf8');
    const tables = [...html.matchAll(/<table\b[^>]*>/gi)].map(match => match[0]);
    assert.ok(tables.length > 0, page + ' must contain at least one table');
    for (const table of tables) {
      assert.match(table, /tabindex="0"/, page + ' table must be keyboard focusable');
      assert.match(table, /aria-label="/, page + ' table must have an accessible name');
    }
  }
});
