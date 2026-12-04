'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { buildRequestUrls, collectUnComtradeDryRun } = require('../scripts/collect-un-comtrade-dry-run.cjs');

const query = {
  reporterCode: 36, period: '2023', partnerCode: 0, flowCode: 'X',
  cmdCode: 'TOTAL', typeCode: 'C', freqCode: 'A', clCode: 'HS',
  classificationSearchCode: 'HS'
};

function fixtures() {
  return [
    { count: 1, data: [{
      typeCode: 'C', freqCode: 'A', period: '2023', reporterCode: 36,
      partnerCode: 0, flowCode: 'X', cmdCode: 'TOTAL',
      classificationSearchCode: 'HS', classificationCode: 'H6',
      primaryValue: 123.45, isAggregate: true, isReported: true
    }] },
    { count: 1, data: [{
      reporterCode: 36, period: 2023, typeCode: 'C', freqCode: 'A',
      datasetCode: 202303090001,
      notes: [{
        reporterCode: 36, period: 2023, classificationCode: 'H6',
        currency: 'USD', exportConvFactor: '1', exportValuation: 'FOB',
        exportPartnerCountry: 'Last Known Destination',
        publicationDate: '2024-03-09T17:58:13.15'
      }]
    }] },
    { count: 1, data: [{
      reporterCode: 36, period: 2023, typeCode: 'C', freqCode: 'A',
      datasetCode: 202303090001, classificationCode: 'H6',
      totalRecords: 1, datasetChecksum: -123,
      firstReleased: '2024-03-09T17:58:13.15',
      lastReleased: '2024-03-09T17:58:13.15'
    }] }
  ];
}

function mockFetch(payloads, calls = []) {
  return async (url, options) => {
    calls.push({ url, method: options.method, redirect: options.redirect });
    const payload = payloads[calls.length - 1];
    return { ok: true, status: 200, text: async () => JSON.stringify(payload) };
  };
}

test('builds only official HTTPS Preview, Metadata and getDA endpoints with bounded dataset filters', () => {
  const urls = buildRequestUrls(query);
  assert.equal(Object.keys(urls).length, 3);
  assert.ok(Object.values(urls).every((url) => url.startsWith('https://comtradeapi.un.org/public/v1/')));
  const preview = new URL(urls.preview);
  const metadata = new URL(urls.metadata);
  const availability = new URL(urls.availability);
  assert.equal(preview.searchParams.get('reporterCode'), '36');
  assert.equal(preview.searchParams.get('period'), '2023');
  assert.equal(preview.searchParams.get('partnerCode'), '0');
  assert.equal(metadata.searchParams.get('reporterCode'), '36');
  assert.equal(metadata.searchParams.get('period'), '2023');
  assert.equal(availability.searchParams.get('reportercode'), '36');
  assert.equal(availability.searchParams.get('period'), '2023');
  assert.equal(availability.searchParams.has('reporterCode'), false);
  assert.equal(metadata.pathname, '/public/v1/getMetadata/C/A/HS');
  assert.equal(availability.pathname, '/public/v1/getDa/C/A/HS');
});

test('dry-run makes exactly three sequential GETs and never writes or publishes', async () => {
  const calls = [];
  const report = await collectUnComtradeDryRun(query, {
    fetchImpl: mockFetch(fixtures(), calls),
    retrievedAt: '2026-12-02T00:00:00.000Z'
  });
  assert.equal(calls.length, 3);
  assert.ok(calls.every((call) => call.method === 'GET' && call.redirect === 'error'));
  assert.deepEqual(report, {
    mode: 'dry_run', requestsMade: 3, writesPerformed: 0,
    publicationAttempted: false, candidate: report.candidate
  });
  assert.equal(report.candidate.status, 'validated_candidate_only');
  assert.equal(report.candidate.publishable, false);
  assert.equal(report.candidate.sourceVintage.datasetChecksum, -123);
});

test('rejects malformed query before making any request', async () => {
  let calls = 0;
  await assert.rejects(
    () => collectUnComtradeDryRun({ ...query, reporterCode: 'not-a-code' }, {
      fetchImpl: async () => { calls += 1; }
    }),
    /reporterCode must be a positive integer/
  );
  assert.equal(calls, 0);
});

test('stops immediately on HTTP errors without requesting later endpoints', async () => {
  const calls = [];
  await assert.rejects(
    () => collectUnComtradeDryRun(query, {
      fetchImpl: async (url, options) => {
        calls.push({ url, method: options.method });
        return { ok: false, status: 429, text: async () => '' };
      }
    }),
    /preview request failed with HTTP 429/
  );
  assert.equal(calls.length, 1);
});

test('rejects oversized API responses before parsing', async () => {
  await assert.rejects(
    () => collectUnComtradeDryRun(query, {
      fetchImpl: async () => ({ ok: true, status: 200, text: async () => ' '.repeat(1024 * 1024 + 1) })
    }),
    /exceeds the 1 MiB dry-run limit/
  );
});

test('sets redirect policy to error on every public request', async () => {
  const calls = [];
  const report = await collectUnComtradeDryRun(query, {
    fetchImpl: mockFetch(fixtures(), calls)
  });
  assert.equal(report.requestsMade, 3);
  assert.ok(calls.every((call) => call.redirect === 'error'));
});
