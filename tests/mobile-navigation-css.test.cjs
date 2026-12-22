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

const walletHtml = fs.readFileSync('wallet.html', 'utf8');

test('ZHAKIN Wallet mobile layout retains responsive and touch-safe controls', () => {
  assert.match(walletHtml, /@media\s*\(max-width:\s*600px\)/);
  assert.match(walletHtml, /\.wallet-page\s*\{[^}]*overflow-wrap:\s*anywhere/s);
  assert.match(walletHtml, /\.wallet-action\s*\{[^}]*min-height:\s*44px/s);
  assert.match(walletHtml, /wallet-dialog[^}]*max-height:\s*calc\(100dvh/s);
});

test('ZHAKIN Wallet clearly labels demo balances and disconnected real accounts', () => {
  assert.match(walletHtml, /Демо-режим\s*·\s*только тестовые данные/);
  assert.match(walletHtml, /Личный аккаунт, реальный баланс и операции пока не подключены/);
  assert.match(walletHtml, /Вымышленное значение для демонстрации интерфейса/);
});

const itgHtml = fs.readFileSync('international-trading-group.html', 'utf8');
const itgCss = fs.readFileSync('assets/css/itg-commercial-tools.css', 'utf8');
const itgJs = fs.readFileSync('assets/js/itg-deal-calculator.js', 'utf8');
const itgPresentation = fs.readFileSync('international-trading-group-presentation.html', 'utf8');

test('INTERNATIONAL TRADING GROUP exposes PDF-ready presentation and calculator from the hero', () => {
  const heroEnd = itgHtml.indexOf('</section>', itgHtml.indexOf('class="itg-hero"'));
  const actionsStart = itgHtml.indexOf('class="itg-actions"');
  assert.ok(heroEnd !== -1 && actionsStart > heroEnd && actionsStart < heroEnd + 500);
  assert.match(itgHtml, /international-trading-group-presentation\.html/);
  assert.match(itgHtml, /href="#deal-calculator"/);
  assert.match(itgHtml, /id="deal-calculator"/);
  assert.match(itgHtml, /itg-deal-calculator\.js/);
  assert.match(itgCss, /@media\s*\(max-width:\s*600px\)/);
});

test('deal calculator calculates locally and does not imply a live quote or FX conversion', () => {
  assert.match(itgJs, /qty\s*\*\s*price/);
  assert.match(itgJs, /addEventListener\('input'/);
  assert.match(itgJs, /Intl\.NumberFormat/);
  assert.match(itgHtml, /Валюта — единица отображения введённых значений, конвертация не производится/);
  assert.match(itgHtml, /не является офертой, котировкой/);
});

test('ITG presentation includes explicit print-to-PDF action and formation-stage disclaimer', () => {
  assert.match(itgPresentation, /window\.print\(\)/);
  assert.match(itgPresentation, /Направление находится в стадии формирования/);
  assert.match(itgPresentation, /@media print/);
});
