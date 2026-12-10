const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const pages = [
  'index.html',
  'centers/index.html',
  'centers/asset-valuation/index.html',
  'centers/analytical/index.html',
  'intelligence.html',
  'projects.html'
];

test('primary site pages expose a keyboard skip link and focusable main landmark', () => {
  for (const path of pages) {
    const html = fs.readFileSync(path, 'utf8');
    assert.match(html, /<a class="site-skip-link" href="#site-main">Перейти к основному содержимому<\/a>/, path);
    assert.match(html, /<main id="site-main"[^>]*tabindex="-1"/, path);
  }
});

test('shared skip link is visible on keyboard focus and has a visible focus indicator', () => {
  const css = fs.readFileSync('assets/css/style.css', 'utf8');
  assert.match(css, /\.site-skip-link\s*\{/);
  assert.match(css, /\.site-skip-link:focus[^\{]*\{[^}]*transform:\s*translateY\(0\)/);
  assert.match(css, /\.site-skip-link:focus[^\{]*\{[^}]*outline:\s*2px solid/);
});
