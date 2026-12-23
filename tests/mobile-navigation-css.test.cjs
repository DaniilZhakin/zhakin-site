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


// Exercise calculator behaviour without a browser or network.
const vm = require('node:vm');
function calculatorFixture() {
  const values = { quantity: '1000', price: '250', logistics: '1000', port: '500',
    freight: '2000', insurance: '100', other: '400', financing: '2' };
  const makeElement = (value = '') => ({
    value, textContent: '', dataset: {}, handlers: {},
    addEventListener(type, fn) { this.handlers[type] = fn; },
    emit(type) { this.handlers[type]?.(); }
  });
  const inputs = Object.fromEntries(Object.entries(values).map(([key, value]) => {
    const el = makeElement(value);
    el.dataset.defaultValue = key === 'quantity' ? '1000' : key === 'price' ? '250' : '0';
    return [key, el];
  }));
  const currency = makeElement('USD'), reset = makeElement();
  const outputs = Object.fromEntries(['purchase','extras','total','unit'].map(k => [k, makeElement()]));
  const root = {
    querySelectorAll: () => Object.values(inputs),
    querySelector(selector) {
      if (selector === '[data-calc-currency]') return currency;
      if (selector === '[data-calc-reset]') return reset;
      const input = selector.match(/^\[data-calc-input="([^"]+)"\]$/);
      if (input) return inputs[input[1]];
      const output = selector.match(/^\[data-calc-(purchase|extras|total|unit)\]$/);
      return output ? outputs[output[1]] : null;
    }
  };
  vm.runInNewContext(itgJs, { document: { querySelector: () => root }, Intl });
  return { inputs, currency, reset, outputs };
}

test('ITG calculator includes financing on purchase and all entered expenses', () => {
  const { outputs } = calculatorFixture();
  assert.equal(outputs.purchase.textContent, '250\u00a0000,00 USD');
  assert.equal(outputs.extras.textContent, '9\u00a0080,00 USD');
  assert.equal(outputs.total.textContent, '259\u00a0080,00 USD');
  assert.equal(outputs.unit.textContent, '259,08 USD');
});

test('ITG calculator updates inputs, currency label, zero quantity and reset', () => {
  const { inputs, currency, reset, outputs } = calculatorFixture();
  inputs.quantity.value = '0'; inputs.quantity.emit('input');
  assert.equal(outputs.unit.textContent, '—');
  currency.value = 'EUR'; currency.emit('change');
  assert.match(outputs.total.textContent, / EUR$/);
  inputs.price.value = '-10'; inputs.price.emit('input');
  assert.equal(outputs.purchase.textContent, '0,00 EUR');
  reset.emit('click');
  assert.equal(currency.value, 'USD');
  assert.equal(outputs.total.textContent, '250\u00a0000,00 USD');
  assert.equal(outputs.unit.textContent, '250,00 USD');
});


test('analytical publication tables use accessible horizontal scroll regions on mobile', () => {
  const css = fs.readFileSync('assets/css/responsive-article-tables.css', 'utf8');
  assert.match(css, /overflow-x:\s*auto/);
  assert.match(css, /:focus-visible/);
  assert.match(css, /overscroll-behavior-x:\s*contain/);
  const pages = ["publications/ai-infrastructure-economy.html","publications/ai-infrastructure.html","publications/ai-parliament.html","publications/personal-growth-hidden-meanings.html","publications/ai-markets-valuation.html","publications/digital-sovereignty-satellite-networks.html","publications/food-infrastructure.html","publications/future-without-money.html","publications/global-dependence-map.html","publications/global-economy-after-sanctions.html","publications/machiavelli-to-hobbes-state-security.html","publications/platform-economy-infrastructure.html","publications/price-discovery.html","publications/system-workability.html"];
  let totalTables = 0;
  for (const page of pages) {
    const html = fs.readFileSync(page, 'utf8');
    assert.ok(html.includes('responsive-article-tables.css'), page + ': stylesheet is required');
    const tableCount = (html.match(/<table\b/g) || []).length;
    const regionCount = (html.match(/class="table-scroll"/g) || []).length;
    assert.equal(regionCount, tableCount, page + ': each table needs exactly one scroll region');
    totalTables += tableCount;
  }
  assert.equal(totalTables, 13);
});
