'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { validatedRows, selectCards, formatValue } = require('../assets/js/analytical-monitoring-live-cards');

const source = { name: 'Bank of Russia', url: 'https://www.cbr.ru/scripts/XML_daily.asp' };
const row = (overrides = {}) => ({
  indicator_id: 'macro.fx_official', series_key: 'RUB/USD', value: 80,
  unit: 'RUB_per_1_USD', geography: 'currency_pair', reference_period: '2026-12-17',
  source, retrieved_at: '2026-12-16T18:00:00.000Z', validation_status: 'validated',
  ...overrides
});

test('only sourced, timestamped, validated records enter the monitoring cards', () => {
  const snapshot = { schema_version: '1.0.0', status: 'source_fetched_validated', observations: [
    row(), row({ validation_status: 'pending' }), row({ source: { name: 'Unknown', url: 'javascript:alert(1)' } }),
    row({ value: NaN }), row({ retrieved_at: null })
  ] };
  assert.equal(validatedRows(snapshot).length, 1);
});

test('latest observation is selected per series without mixing reference periods', () => {
  const snapshot = { schema_version: '1.0.0', status: 'source_fetched_validated', observations: [
    row({ value: 79, reference_period: '2026-12-16' }),
    row({ value: 81, reference_period: '2026-12-17' }),
    row({ indicator_id: 'macro.fx_official', series_key: 'RUB/EUR', value: 90 }),
    row({ indicator_id: 'macro.fx_official', series_key: 'RUB/CNY', value: 12 }),
    row({ indicator_id: 'tech.rd_gdp', series_key: 'USA/GB.XPD.RSDV.GD.ZS', geography: 'USA',
      unit: 'percent_GDP', source: { ...source, indicator_code: 'GB.XPD.RSDV.GD.ZS' }, value: 3.4 })
  ] };
  const cards = selectCards(snapshot);
  assert.deepEqual(cards.map(item => item && item.value), [81, 90, 12, 3.4]);
  assert.equal(formatValue(cards[3]), '3,4%');
});

test('missing required series remains explicitly unavailable', () => {
  const cards = selectCards({ schema_version: '1.0.0', status: 'source_fetched_validated', observations: [row()] });
  assert.deepEqual(cards.map(Boolean), [true, false, false, false]);
  assert.equal(formatValue(null), 'Нет данных');
});
