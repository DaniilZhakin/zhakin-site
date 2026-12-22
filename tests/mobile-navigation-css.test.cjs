const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');

const css = fs.readFileSync('assets/css/style.css', 'utf8');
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

test('mobile header uses a compact three-column layout', () => {
  const mobileStart = css.lastIndexOf('/* Compact mobile header:');
  assert.notEqual(mobileStart, -1, 'compact mobile header rules must exist');
  const mobileHeader = css.slice(mobileStart);
  assert.match(mobileHeader, /grid-template-columns:\s*minmax\(0,1fr\)\s+auto\s+auto\s*;/);
  assert.match(mobileHeader, /\.header-container\s*\{[\s\S]*?gap:\s*8px\s*;/);
  assert.match(mobileHeader, /#zhakin-accessibility\s*\{[\s\S]*?order:\s*2\s*;/);
});

test('mobile header keeps accessibility controls compact and brand text shrinkable', () => {
  const mobileStart = css.lastIndexOf('/* Compact mobile header:');
  const mobileHeader = css.slice(mobileStart);
  assert.match(mobileHeader, /#zhakin-accessibility\s*\{[\s\S]*?gap:\s*3px\s*;/);
  assert.match(mobileHeader, /#zhakin-accessibility button\s*\{[\s\S]*?min-width:\s*26px\s*;/);
  assert.match(mobileHeader, /\.brand\s*\{[\s\S]*?min-width:\s*0\s*;/);
  assert.match(mobileHeader, /\.brand-subtitle\s*\{[\s\S]*?overflow-wrap:\s*anywhere\s*;/);
});
