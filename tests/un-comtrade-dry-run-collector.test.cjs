'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { buildRequestUrls, collectUnComtradeDryRun } = require('../scripts/collect-un-comtrade-dry-run.cjs');
const { parseUnComtradeCandidate } = require('../scripts/parse-un-comtrade-preview.cjs');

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

test('accepts a captured official Australia 2023 response with lossless datasetCode parsing', async () => {
  const rawResponses = [
    '{"elapsedTime":"0.03 secs","count":1,"data":[{"typeCode":"C","freqCode":"A","period":"2023","reporterCode":36,"flowCode":"X","partnerCode":0,"classificationCode":"H6","classificationSearchCode":"HS","cmdCode":"TOTAL","primaryValue":369235124159.052,"isAggregate":true,"isReported":false}],"error":""}',
    '{"elapsedTime":"0.06 secs","count":1,"data":[{"reporterCode":36,"period":2023,"typeCode":"C","freqCode":"A","datasetCode":20036202301202100,"notes":[{"datasetCode":20036202301202100,"typeCode":"C","freqCode":"A","period":2023,"reporterCode":36,"reporterDescription":"Australia","currency":"AUD","importConvFactor":"0.664367483","exportConvFactor":"0.664367483","tradeSystem":"General","classificationCode":"H6","importValuation":"CIF/FOB","exportValuation":"FOB","importPartnerCountry":"Origin","exportPartnerCountry":"Last Known Destination","publicationDate":"2024-02-07T19:06:37.0133333","publicationDateShort":"2024-02-07"}]}],"error":""}',
    '{"elapsedTime":"0.16 secs","count":1,"data":[{"datasetCode":20036202301202100,"typeCode":"C","freqCode":"A","period":2023,"reporterCode":36,"reporterISO":"AUS","reporterDesc":"Australia","classificationCode":"H6","classificationSearchCode":"HS","totalRecords":678496,"datasetChecksum":-1405316983,"firstReleased":"2024-02-07T18:11:49.53","lastReleased":"2024-02-07T18:11:49.53"}],"error":""}'
  ];
  const calls = [];
  const report = await collectUnComtradeDryRun(query, {
    fetchImpl: async (url, options) => {
      calls.push({ url, method: options.method, redirect: options.redirect });
      const raw = rawResponses[calls.length - 1];
      return { ok: true, status: 200, text: async () => raw };
    },
    retrievedAt: '2026-12-04T20:45:00.000Z'
  });
  assert.equal(calls.length, 3);
  assert.equal(report.candidate.status, 'validated_candidate_only');
  assert.equal(report.candidate.publishable, false);
  assert.equal(report.candidate.sourceVintage.datasetCode, '20036202301202100');
  assert.equal(report.candidate.sourceVintage.totalRecords, 678496);
  assert.equal(report.candidate.sourceVintage.datasetChecksum, -1405316983);
  assert.equal(report.candidate.raw.currency, 'AUD');
  assert.equal(report.candidate.raw.tradeDirection, 'export');
  assert.equal(report.candidate.raw.conversionFactor, 0.664367483);
  assert.equal(report.candidate.raw.valuationBasis, 'FOB');
  assert.equal(report.candidate.raw.partnerCountryInterpretation, 'Last Known Destination');
  assert.equal(report.candidate.raw.isReported, false);
  assert.equal(report.candidate.raw.isAggregate, true);
  assert.equal(report.candidate.query.reporterCode, 36);
  assert.equal(report.candidate.query.period, '2023');
  assert.equal(report.candidate.query.classificationCode, 'H6');
  assert.equal(report.candidate.raw.primaryValue, 369235124159.052);
});


test('uses import-specific metadata for import observations rather than export metadata', async () => {
  const payloads = fixtures();
  const importQuery = { ...query, flowCode: 'M' };
  payloads[0].data[0].flowCode = 'M';
  payloads[0].data[0].primaryValue = 234.56;
  const note = payloads[1].data[0].notes[0];
  note.importConvFactor = '0.5';
  note.importValuation = 'CIF';
  note.importPartnerCountry = 'Origin';
  // Deliberately different export metadata: it must not leak into the import candidate.
  note.exportConvFactor = '9';
  note.exportValuation = 'FOB';
  note.exportPartnerCountry = 'Last Known Destination';

  const report = await collectUnComtradeDryRun(importQuery, {
    fetchImpl: mockFetch(payloads),
    retrievedAt: '2026-12-05T19:00:00.000Z'
  });
  assert.equal(report.candidate.raw.tradeDirection, 'import');
  assert.equal(report.candidate.raw.conversionFactor, 0.5);
  assert.equal(report.candidate.raw.valuationBasis, 'CIF');
  assert.equal(report.candidate.raw.partnerCountryInterpretation, 'Origin');
  assert.equal(report.candidate.raw.primaryValue, 234.56);
  assert.equal(Object.hasOwn(report.candidate.raw, 'exportConvFactor'), false);
});

test('classifies FM foreign imports with import-specific metadata', async () => {
  const payloads = fixtures();
  const foreignImportQuery = { ...query, flowCode: 'FM' };
  payloads[0].data[0].flowCode = 'FM';
  const note = payloads[1].data[0].notes[0];
  note.importConvFactor = '0.75';
  note.importValuation = 'CIF';
  note.importPartnerCountry = 'Origin';
  const report = await collectUnComtradeDryRun(foreignImportQuery, {
    fetchImpl: mockFetch(payloads),
    retrievedAt: '2026-12-05T20:00:00.000Z'
  });
  assert.equal(report.candidate.raw.tradeDirection, 'import');
  assert.equal(report.candidate.raw.conversionFactor, 0.75);
  assert.equal(report.candidate.raw.valuationBasis, 'CIF');
  assert.equal(report.candidate.raw.partnerCountryInterpretation, 'Origin');
});

test('parser rejects trade flows without a defined import/export metadata direction', () => {
  const payloads = fixtures();
  const unusualQuery = { ...query, flowCode: 'ZZ' };
  payloads[0].data[0].flowCode = 'ZZ';
  assert.throws(
    () => parseUnComtradeCandidate(
      payloads[0], payloads[1], payloads[2], unusualQuery, '2026-12-05T20:00:00.000Z'
    ),
    /unsupported trade-flow direction for metadata selection/
  );
});
