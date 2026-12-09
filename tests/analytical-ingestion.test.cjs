const test = require('node:test');
const assert = require('node:assert/strict');
const { parseRussianNumber, parseCbrXml, parseWorldBankJson, parseWorldBankComparisonJson, stableObservationSignature, fetchText } = require('../scripts/fetch-analytical-observations.cjs');

const retrievedAt = '2026-11-20T13:00:00.000Z';

test('Russian decimal parser handles comma decimals and rejects malformed values', () => {
  assert.equal(parseRussianNumber('91,2345'), 91.2345);
  assert.equal(parseRussianNumber('1 234,50'), 1234.5);
  assert.equal(parseRussianNumber('not-a-number'), null);
});

test('CBR parser normalizes nominal rates into one-unit RUB quotes with source dates', () => {
  const xml = '<ValCurs Date="20.11.2026" name="Foreign Currency Market"><Valute><CharCode>USD</CharCode><Nominal>1</Nominal><Value>80,5000</Value></Valute><Valute><CharCode>EUR</CharCode><Nominal>10</Nominal><Value>930,0000</Value></Valute><Valute><CharCode>CNY</CharCode><Nominal>10</Nominal><Value>112,0000</Value></Valute></ValCurs>';
  const rows = parseCbrXml(xml, retrievedAt);
  assert.equal(rows.length, 3);
  assert.equal(rows.find((row) => row.series_key === 'RUB/EUR').value, 93);
  assert.equal(rows.find((row) => row.series_key === 'RUB/USD').reference_period, '2026-11-20');
  assert.ok(rows.every((row) => row.retrieved_at === retrievedAt && row.validation_status === 'validated'));
});

test('CBR parser rejects incomplete or malformed source responses', () => {
  assert.throws(() => parseCbrXml('<html>maintenance</html>', retrievedAt), /ValCurs/);
  assert.throws(() => parseCbrXml('<ValCurs Date="20.11.2026"><Valute><CharCode>USD</CharCode><Nominal>0</Nominal><Value>1,00</Value></Valute></ValCurs>', retrievedAt), /invalid rate/);
});

test('World Bank parser selects the latest non-null country-year observation and retains vintage metadata', () => {
  const payload = [{ lastupdated: '2026-10-01' }, [
    { date: '2022', value: 3.45 },
    { date: '2023', value: null },
    { date: '2021', value: 3.2 }
  ]];
  const [row] = parseWorldBankJson(payload, retrievedAt);
  assert.equal(row.value, 3.45);
  assert.equal(row.reference_period, '2022');
  assert.equal(row.source_release_date, '2026-10-01');
  assert.equal(row.geography, 'USA');
});

test('World Bank parser does not manufacture observations when source data is empty', () => {
  assert.throws(() => parseWorldBankJson([{ lastupdated: '2026-10-01' }, [{ date: '2024', value: null }]], retrievedAt), /no non-null/);
});


test('Stable snapshot comparison ignores retrieval timestamps but detects source value and period revisions', () => {
  const base = {
    observations: [{
      series_key: 'RUB/USD',
      value: 80,
      unit: 'RUB_per_1_USD',
      geography: 'currency_pair',
      reference_period: '2026-11-20',
      source: { name: 'Bank of Russia', url: 'https://www.cbr.ru/scripts/XML_daily.asp' },
      source_release_date: '2026-11-20',
      retrieved_at: '2026-11-20T08:00:00.000Z',
      revision_status: 'source_published'
    }]
  };
  const rechecked = structuredClone(base);
  rechecked.observations[0].retrieved_at = '2026-11-21T08:00:00.000Z';
  assert.deepEqual(stableObservationSignature(base), stableObservationSignature(rechecked));

  const revised = structuredClone(base);
  revised.observations[0].value = 81;
  assert.notDeepEqual(stableObservationSignature(base), stableObservationSignature(revised));
});

test('World Bank comparison parser retains latest non-null observations for all eight requested countries', () => {
  const countries = ['USA', 'CHN', 'DEU', 'JPN', 'KOR', 'GBR', 'FRA', 'RUS'];
  const rows = countries.flatMap((code) => [
    { countryiso3code: code, country: { id: code, value: code }, date: '2022', value: 2.1 },
    { countryiso3code: code, country: { id: code, value: code }, date: '2023', value: null },
    { countryiso3code: code, country: { id: code, value: code }, date: '2021', value: 1.9 }
  ]);
  const result = parseWorldBankComparisonJson([{ lastupdated: '2026-11-11' }, rows], retrievedAt);
  assert.equal(result.length, 16);
  assert.deepEqual([...new Set(result.map(row => row.geography))].sort(), countries.sort());
  assert.ok(result.every(row => row.validation_status === 'validated' && row.source_release_date === '2026-11-11'));
  assert.equal(result.find(row => row.geography === 'USA' && row.reference_period === '2022').reference_period, '2022');
  assert.equal(result.find(row => row.geography === 'USA').country_name, 'США');
});

test('World Bank comparison parser rejects incomplete country coverage rather than filling missing countries', () => {
  const result = [{ countryiso3code: 'USA', country: { id: 'USA', value: 'United States' }, date: '2023', value: 3.4 }];
  assert.throws(() => parseWorldBankComparisonJson([{ lastupdated: '2026-11-11' }, result], retrievedAt), /no non-null R&D observation/);
});

const { parseUnComtradeCandidate, parseComtradeApiJson } = require('../scripts/parse-un-comtrade-preview.cjs');

// Synthetic fixtures mirror the documented response shape; they are not live trade observations.
function syntheticComtradeResponses() {
  const preview = {
    count: 1,
    data: [{
      typeCode: 'C',
      freqCode: 'A',
      period: '2023',
      reporterCode: 36,
      partnerCode: 0,
      flowCode: 'X',
      cmdCode: 'TOTAL',
      classificationSearchCode: 'HS',
      classificationCode: 'H6',
      primaryValue: 123456789.01,
      isAggregate: true,
      isReported: true
    }]
  };
  const metadata = {
    count: 1,
    data: [{
      reporterCode: 36,
      period: 2023,
      typeCode: 'C',
      freqCode: 'A',
      datasetCode: 202303090001,
      notes: [{
        reporterCode: 36,
        period: 2023,
        classificationCode: 'H6',
        currency: 'USD',
        exportConvFactor: '1',
        exportValuation: 'FOB',
        exportPartnerCountry: 'Last Known Destination',
        publicationDate: '2024-03-09T17:58:13.15'
      }]
    }]
  };
  const availability = { count: 1, data: [{ reporterCode: 36, period: 2023, typeCode: 'C', freqCode: 'A', datasetCode: 202303090001, classificationCode: 'H6', totalRecords: 1, datasetChecksum: -1405316983, firstReleased: '2024-03-09T17:58:13.15', lastReleased: '2024-03-09T17:58:13.15' }] };
  return { preview, metadata, availability };
}

const comtradeExpected = {
  typeCode: 'C',
  freqCode: 'A',
  reporterCode: 36,
  period: '2023',
  partnerCode: 0,
  flowCode: 'X',
  cmdCode: 'TOTAL',
  classificationSearchCode: 'HS'
};

test('UN Comtrade parser validates one aggregate preview row against matching dataset metadata', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const candidate = parseUnComtradeCandidate(preview, metadata, availability, comtradeExpected, retrievedAt);
  assert.equal(candidate.status, 'validated_candidate_only');
  assert.equal(candidate.publishable, false);
  assert.equal(candidate.query.classificationCode, 'H6');
  assert.equal(candidate.raw.primaryValue, 123456789.01);
  assert.equal(candidate.raw.currency, 'USD');
  assert.equal(candidate.raw.tradeDirection, 'export');
  assert.equal(candidate.raw.conversionFactor, 1);
  assert.equal(candidate.raw.valuationBasis, 'FOB');
  assert.equal(candidate.raw.partnerCountryInterpretation, 'Last Known Destination');
  assert.equal(candidate.raw.isAggregate, true);
  assert.equal(candidate.raw.isReported, true);
  assert.equal(candidate.sourceVintage.datasetChecksum, -1405316983);
  assert.equal(candidate.sourceVintage.totalRecords, 1);
  assert.match(candidate.provenance.sourceUrl, /reporterCode=36/);
  assert.equal(candidate.provenance.retrievedAt, retrievedAt);
});

test('UN Comtrade parser rejects count mismatches and multiple aggregate rows', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  assert.throws(() => parseUnComtradeCandidate({ ...preview, count: 2 }, metadata, availability, comtradeExpected, retrievedAt), /count does not match/);
  assert.throws(() => parseUnComtradeCandidate({ count: 2, data: [preview.data[0], preview.data[0]] }, metadata, availability, comtradeExpected, retrievedAt), /exactly one/);
});

test('UN Comtrade parser rejects query identity drift and invalid primary values', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const wrongPartner = structuredClone(preview);
  wrongPartner.data[0].partnerCode = 124;
  assert.throws(() => parseUnComtradeCandidate(wrongPartner, metadata, availability, comtradeExpected, retrievedAt), /partnerCode/);
  const invalidValue = structuredClone(preview);
  invalidValue.data[0].primaryValue = 'not-a-number';
  assert.throws(() => parseUnComtradeCandidate(invalidValue, metadata, availability, comtradeExpected, retrievedAt), /primaryValue/);
});

test('UN Comtrade parser rejects metadata classification or currency gaps', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const wrongClassification = structuredClone(metadata);
  wrongClassification.data[0].notes[0].classificationCode = 'H5';
  assert.throws(() => parseUnComtradeCandidate(preview, wrongClassification, availability, comtradeExpected, retrievedAt), /classification/);
  const missingCurrency = structuredClone(metadata);
  delete missingCurrency.data[0].notes[0].currency;
  assert.throws(() => parseUnComtradeCandidate(preview, missingCurrency, availability, comtradeExpected, retrievedAt), /currency/);
});

test('UN Comtrade parser never marks a candidate publishable', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const candidate = parseUnComtradeCandidate(preview, metadata, availability, comtradeExpected, retrievedAt);
  assert.equal(candidate.publishable, false);
});

test('UN Comtrade parser rejects missing or mismatched availability provenance', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, { count: 0, data: [] }, comtradeExpected, retrievedAt), /exactly one/);
  const wrongDataset = structuredClone(availability);
  wrongDataset.data[0].datasetCode = 999;
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, wrongDataset, comtradeExpected, retrievedAt), /datasetCode mismatch/);
  const invalidChecksum = structuredClone(availability);
  invalidChecksum.data[0].datasetChecksum = 'unknown';
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, invalidChecksum, comtradeExpected, retrievedAt), /datasetChecksum/);
  const outOfRangeChecksum = structuredClone(availability);
  outOfRangeChecksum.data[0].datasetChecksum = 2147483648;
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, outOfRangeChecksum, comtradeExpected, retrievedAt), /signed 32-bit/);
  const unsafeDatasetCode = structuredClone(availability);
  unsafeDatasetCode.data[0].datasetCode = 20036202301202100;
  const unsafeMetadata = structuredClone(metadata);
  unsafeMetadata.data[0].datasetCode = 20036202301202100;
  assert.throws(() => parseUnComtradeCandidate(preview, unsafeMetadata, unsafeDatasetCode, comtradeExpected, retrievedAt), /safe integer precision/);
  const reversedRelease = structuredClone(availability);
  reversedRelease.data[0].firstReleased = '2025-01-01T00:00:00Z';
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, reversedRelease, comtradeExpected, retrievedAt), /inconsistent/);
});


test('UN Comtrade parser retains ordered publication-note history and selects latest note', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const first = { ...metadata.data[0].notes[0], publicationDate: '2024-01-01T10:00:00.000', publicationNote: 'First release' };
  const second = { ...metadata.data[0].notes[0], publicationDate: '2024-03-09T17:58:13.150', publicationNote: 'Revision 1' };
  const latest = { ...metadata.data[0].notes[0], publicationDate: '2024-03-09T17:58:13.151', publicationNote: 'Revision 2', currency: 'AUD' };
  metadata.data[0].notes = [latest, first, second];
  const candidate = parseUnComtradeCandidate(preview, metadata, availability, comtradeExpected, retrievedAt);
  assert.equal(candidate.provenance.publicationDate, latest.publicationDate);
  assert.deepEqual(candidate.provenance.publicationNotes.map(note => note.publicationNote), ['First release', 'Revision 1', 'Revision 2']);
  assert.equal(candidate.raw.currency, 'AUD');
});

test('UN Comtrade parser rejects ambiguous or mixed-timezone publication histories', () => {
  const { preview, metadata, availability } = syntheticComtradeResponses();
  const duplicateA = { ...metadata.data[0].notes[0], publicationDate: '2024-03-09T17:58:13.150', publicationNote: 'A' };
  const duplicateB = { ...metadata.data[0].notes[0], publicationDate: '2024-03-09T17:58:13.150', publicationNote: 'B' };
  metadata.data[0].notes = [duplicateA, duplicateB];
  assert.throws(() => parseUnComtradeCandidate(preview, metadata, availability, comtradeExpected, retrievedAt), /ambiguous duplicate/);

  const mixed = syntheticComtradeResponses();
  mixed.metadata.data[0].notes = [
    { ...mixed.metadata.data[0].notes[0], publicationDate: '2024-01-01T10:00:00' },
    { ...mixed.metadata.data[0].notes[0], publicationDate: '2024-03-09T17:58:13Z' }
  ];
  assert.throws(() => parseUnComtradeCandidate(mixed.preview, mixed.metadata, mixed.availability, comtradeExpected, retrievedAt), /mix timezone-aware/);
});

test('UN Comtrade raw JSON boundary preserves 17-digit datasetCode without Number rounding', () => {
  const raw = '{"count":1,"data":[{"datasetCode":20036202301202100,"datasetChecksum":-1405316983}]}';
  const parsed = parseComtradeApiJson(raw, 'availability');
  assert.equal(parsed.data[0].datasetCode, '20036202301202100');
  assert.equal(parsed.data[0].datasetChecksum, -1405316983);
  assert.equal(Number.isSafeInteger(Number(parsed.data[0].datasetCode)), false);
});


test('UN Comtrade live AUS 2023 responses pass lossless parser end-to-end', () => {
  // Captured directly from the official Public API on 2026-11-30.
  // DatasetCode is deliberately left unquoted in raw JSON to exercise lossless parsing.
  const previewRaw = '{"count":1,"data":[{"typeCode":"C","freqCode":"A","period":"2023","reporterCode":36,"flowCode":"X","partnerCode":0,"classificationCode":"H6","classificationSearchCode":"HS","cmdCode":"TOTAL","primaryValue":369235124159.052,"isReported":false,"isAggregate":true}],"error":""}';
  const availabilityRaw = '{"count":1,"data":[{"datasetCode":20036202301202100,"typeCode":"C","freqCode":"A","period":2023,"reporterCode":36,"reporterISO":"AUS","classificationCode":"H6","totalRecords":678496,"datasetChecksum":-1405316983,"firstReleased":"2024-02-07T18:11:49.53","lastReleased":"2024-02-07T18:11:49.53"}],"error":""}';
  const metadataRaw = '{"count":1,"data":[{"reporterCode":36,"period":2023,"typeCode":"C","freqCode":"A","datasetCode":20036202301202100,"notes":[{"datasetCode":20036202301202100,"typeCode":"C","freqCode":"A","period":2023,"reporterCode":36,"currency":"AUD","exportConvFactor":"0.664367483","classificationCode":"H6","exportValuation":"FOB","exportPartnerCountry":"Last Known Destination","publicationDate":"2024-02-07T19:06:37.0133333"}]}],"error":""}';
  const preview = parseComtradeApiJson(previewRaw, 'preview');
  const availability = parseComtradeApiJson(availabilityRaw, 'availability');
  const metadata = parseComtradeApiJson(metadataRaw, 'metadata');
  const expected = { reporterCode: 36, period: 2023, partnerCode: 0, flowCode: 'X', cmdCode: 'TOTAL', typeCode: 'C', freqCode: 'A', clCode: 'HS', classificationSearchCode: 'HS' };
  const candidate = parseUnComtradeCandidate(preview, metadata, availability, expected, '2026-11-30T11:02:14Z');
  assert.equal(candidate.status, 'validated_candidate_only');
  assert.equal(candidate.publishable, false);
  assert.equal(candidate.raw.primaryValue, 369235124159.052);
  assert.equal(candidate.raw.currency, 'AUD');
  assert.equal(candidate.raw.isAggregate, true);
  assert.equal(candidate.raw.isReported, false);
  assert.equal(candidate.sourceVintage.datasetCode, '20036202301202100');
  assert.equal(candidate.sourceVintage.totalRecords, 678496);
  assert.equal(candidate.sourceVintage.datasetChecksum, -1405316983);
  assert.equal(candidate.provenance.publicationDate, '2024-02-07T19:06:37.0133333');
});


test('official source fetch retries HTTP 429 when Retry-After permits an immediate retry', async (t) => {
  let calls = 0;
  t.mock.method(globalThis, 'fetch', async () => {
    calls += 1;
    if (calls === 1) return new Response('rate limited', { status: 429, headers: { 'retry-after': '0' } });
    return new Response('<ValCurs />', { status: 200 });
  });
  const body = await fetchText('https://official-source.example/data');
  assert.equal(body, '<ValCurs />');
  assert.equal(calls, 2);
});
