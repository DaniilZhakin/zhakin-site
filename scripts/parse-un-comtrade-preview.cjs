#!/usr/bin/env node
'use strict';

// Isolated contract parser for UN Comtrade Public API.
// This module does not fetch, publish, or write observations. Test fixtures are synthetic.
const ISO_CURRENCY = /^[A-Z]{3}$/;

function fail(message) {
  throw new Error('UN Comtrade: ' + message);
}

function numeric(value) {
  if (value === null || value === undefined || value === '') return null;
  const result = Number(value);
  return Number.isFinite(result) ? result : null;
}

function validDate(value) {
  return typeof value === 'string' && Number.isFinite(Date.parse(value));
}

function validateEnvelope(payload, label) {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    fail(label + ' response must be an object');
  }
  if (payload.error && String(payload.error).trim()) {
    fail(label + ' response contains API error: ' + String(payload.error));
  }
  if (!Number.isInteger(payload.count) || payload.count < 0 || !Array.isArray(payload.data)) {
    fail(label + ' response has an invalid count/data envelope');
  }
  if (payload.count !== payload.data.length) {
    fail(label + ' count does not match data length');
  }
  return payload.data;
}

function validateExpected(expected) {
  if (!expected || typeof expected !== 'object') fail('expected query identity is required');
  const required = ['reporterCode', 'period', 'partnerCode', 'flowCode', 'cmdCode'];
  for (const key of required) {
    if (expected[key] === undefined || expected[key] === null || String(expected[key]).trim() === '') {
      fail('expected query is missing ' + key);
    }
  }
}

function assertIdentity(row, expected, keys, label) {
  for (const key of keys) {
    if (String(row[key]) !== String(expected[key])) {
      fail(label + ' identity mismatch for ' + key);
    }
  }
}

// Preserve the exact decimal token for Comtrade's large datasetCode before JSON.parse
// converts it to an imprecise JavaScript Number. Pass raw API response text through
// this boundary before calling parseUnComtradeCandidate.
function parseComtradeApiJson(rawText, label) {
  if (typeof rawText !== 'string') fail((label || 'API') + ' response must be raw JSON text');
  const lossless = rawText.replace(/("datasetCode"\s*:\s*)(\d+)(?=\s*[,}])/g, '$1\"$2\"');
  try {
    return JSON.parse(lossless);
  } catch (error) {
    fail((label || 'API') + ' response is not valid JSON: ' + error.message);
  }
}

function parseUnComtradeCandidate(previewPayload, metadataPayload, availabilityPayload, expected, retrievedAt) {
  validateExpected(expected);
  if (!validDate(retrievedAt)) fail('retrievedAt must be a valid timestamp');

  const typeCode = String(expected.typeCode || 'C');
  const freqCode = String(expected.freqCode || 'A');
  const previewRows = validateEnvelope(previewPayload, 'preview');
  if (previewRows.length !== 1) fail('preview must contain exactly one aggregate record');
  const row = previewRows[0];
  if (!row || typeof row !== 'object' || Array.isArray(row)) fail('preview record must be an object');
  if (row.isAggregate !== true) fail('preview record must be explicitly marked as an aggregate');
  if (typeof row.isReported !== 'boolean') fail('preview is missing the isReported provenance flag');

  assertIdentity(row, expected, [
    'reporterCode', 'period', 'partnerCode', 'flowCode', 'cmdCode'
  ], 'preview');
  if (String(row.typeCode) !== typeCode) fail('preview identity mismatch for typeCode');
  if (String(row.freqCode) !== freqCode) fail('preview identity mismatch for freqCode');
  if (expected.classificationSearchCode &&
      String(row.classificationSearchCode) !== String(expected.classificationSearchCode)) {
    fail('preview classification search code mismatch');
  }
  if (typeof row.classificationCode !== 'string' || !row.classificationCode.trim()) {
    fail('preview is missing the actual classificationCode');
  }
  const primaryValue = numeric(row.primaryValue);
  if (primaryValue === null || primaryValue < 0) fail('preview primaryValue must be finite and non-negative');

  const metadataRows = validateEnvelope(metadataPayload, 'metadata');
  const matchingDatasets = metadataRows.filter((dataset) =>
    dataset && String(dataset.reporterCode) === String(expected.reporterCode) &&
    String(dataset.period) === String(expected.period) &&
    String(dataset.typeCode) === typeCode && String(dataset.freqCode) === freqCode
  );
  if (matchingDatasets.length !== 1) fail('metadata must identify exactly one matching reporter-period dataset');

  const dataset = matchingDatasets[0];
  const notes = Array.isArray(dataset.notes) ? dataset.notes : [];
  if (notes.length === 0) fail('metadata must contain at least one publication note');

  // Publication timestamps may be returned without a timezone suffix. Compare
  // them only within one timestamp convention; never mix naive and offset-aware
  // values or compare them to getDA release timestamps.
  function publicationOrder(value) {
    if (typeof value !== 'string' ||
        !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?$/.test(value) ||
        !validDate(value)) {
      fail('metadata publicationDate must be a valid ISO timestamp');
    }
    const hasZone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value);
    const fraction = (value.match(/\.(\d+)/) || [null, ''])[1];
    const remainder = fraction.length > 3 ? fraction.slice(3).replace(/0+$/, '') : '';
    return { hasZone, epoch: Date.parse(hasZone ? value : value + 'Z'), remainder };
  }

  const orderedNotes = notes.map((note) => {
    if (!note || typeof note !== 'object' || Array.isArray(note)) {
      fail('metadata publication note must be an object');
    }
    if (String(note.reporterCode) !== String(expected.reporterCode) ||
        String(note.period) !== String(expected.period)) {
      fail('metadata publication note identity mismatch');
    }
    if (note.typeCode !== undefined && String(note.typeCode) !== typeCode) {
      fail('metadata publication note typeCode mismatch');
    }
    if (note.freqCode !== undefined && String(note.freqCode) !== freqCode) {
      fail('metadata publication note freqCode mismatch');
    }
    if (note.datasetCode !== undefined && String(note.datasetCode) !== String(dataset.datasetCode)) {
      fail('metadata publication note datasetCode mismatch');
    }
    if (String(note.classificationCode) !== String(row.classificationCode)) {
      fail('metadata classification does not match preview classification');
    }
    if (typeof note.currency !== 'string' || !ISO_CURRENCY.test(note.currency)) {
      fail('metadata currency is missing or invalid');
    }
    // Select metadata by the requested trade-flow direction. Import and export
    // series can have different conversion factors, valuation bases and partner
    // interpretation; never attach export metadata to an import observation.
    const flowCode = String(expected.flowCode);
    const importFlows = new Set(['M', 'FM', 'RM', 'MIP', 'MOP', 'MIF']);
    const exportFlows = new Set(['X', 'RX', 'XIP', 'XOP', 'XIF', 'DX']);
    const tradeDirection = importFlows.has(flowCode) ? 'import' :
      exportFlows.has(flowCode) ? 'export' : null;
    if (!tradeDirection) fail('unsupported trade-flow direction for metadata selection');
    const factorKey = tradeDirection + 'ConvFactor';
    const valuationKey = tradeDirection + 'Valuation';
    const partnerKey = tradeDirection + 'PartnerCountry';
    const factor = numeric(note[factorKey]);
    if (factor === null || factor <= 0) fail('metadata ' + tradeDirection + ' conversion factor is invalid');
    if (typeof note[valuationKey] !== 'string' || !note[valuationKey].trim()) {
      fail('metadata ' + tradeDirection + ' valuation basis is missing');
    }
    if (typeof note[partnerKey] !== 'string' || !note[partnerKey].trim()) {
      fail('metadata ' + tradeDirection + ' partner interpretation is missing');
    }
    const order = publicationOrder(note.publicationDate);
    return { note, order };
  });

  const timezoneModes = new Set(orderedNotes.map(({ order }) => order.hasZone));
  if (timezoneModes.size !== 1) {
    fail('metadata publication timestamps mix timezone-aware and timezone-naive values');
  }
  orderedNotes.sort((left, right) => {
    if (left.order.epoch !== right.order.epoch) return left.order.epoch - right.order.epoch;
    return left.order.remainder.localeCompare(right.order.remainder);
  });
  for (let index = 1; index < orderedNotes.length; index += 1) {
    const previous = orderedNotes[index - 1];
    const current = orderedNotes[index];
    if (previous.order.epoch === current.order.epoch &&
        previous.order.remainder === current.order.remainder &&
        JSON.stringify(previous.note) !== JSON.stringify(current.note)) {
      fail('metadata publication notes have an ambiguous duplicate publicationDate');
    }
  }

  const publicationNotes = orderedNotes.map(({ note }) => ({ ...note }));
  const note = publicationNotes[publicationNotes.length - 1];
  const flowCode = String(expected.flowCode);
  const tradeDirection = new Set(['M', 'FM', 'RM', 'MIP', 'MOP', 'MIF']).has(flowCode) ? 'import' : 'export';
  const conversionFactor = numeric(note[tradeDirection + 'ConvFactor']);
  const valuationBasis = note[tradeDirection + 'Valuation'];
  const partnerCountryInterpretation = note[tradeDirection + 'PartnerCountry'];

  // Require dataset availability metadata so a candidate has a verifiable source vintage.
  const availabilityRows = validateEnvelope(availabilityPayload, 'availability');
  const matchingAvailability = availabilityRows.filter((item) =>
    item && String(item.reporterCode) === String(expected.reporterCode) &&
    String(item.period) === String(expected.period) &&
    String(item.typeCode) === typeCode && String(item.freqCode) === freqCode
  );
  if (matchingAvailability.length !== 1) {
    fail('availability must identify exactly one matching reporter-period dataset');
  }
  const availability = matchingAvailability[0];
  if (String(availability.classificationCode) !== String(row.classificationCode)) {
    fail('availability classification does not match preview classification');
  }
  if (dataset.datasetCode === undefined || availability.datasetCode === undefined ||
      String(dataset.datasetCode) !== String(availability.datasetCode)) {
    fail('metadata and availability datasetCode mismatch');
  }
  // Comtrade emits datasetCode as a 17-digit JSON number. JavaScript cannot
  // represent every such integer exactly; require parseComtradeApiJson() to
  // preserve large identifiers as decimal strings before this validation.
  for (const [label, value] of [['metadata', dataset.datasetCode], ['availability', availability.datasetCode]]) {
    if (typeof value === 'number' && !Number.isSafeInteger(value)) {
      fail(label + ' datasetCode exceeds JavaScript safe integer precision; lossless parsing is required');
    }
    if (typeof value === 'string' && !/^\d+$/.test(value)) {
      fail(label + ' datasetCode must be a decimal integer string');
    }
  }
  const totalRecords = numeric(availability.totalRecords);
  const datasetChecksum = numeric(availability.datasetChecksum);
  if (!Number.isInteger(totalRecords) || totalRecords <= 0) {
    fail('availability totalRecords must be a positive integer');
  }
  // The API exposes datasetChecksum as a signed 32-bit integer; negative
  // values are valid and must not be rejected as missing provenance.
  if (!Number.isInteger(datasetChecksum) || datasetChecksum < -2147483648 || datasetChecksum > 2147483647) {
    fail('availability datasetChecksum is missing or outside the signed 32-bit integer range');
  }
  if (!validDate(availability.firstReleased) || !validDate(availability.lastReleased)) {
    fail('availability release timestamps are missing or invalid');
  }
  if (Date.parse(availability.lastReleased) < Date.parse(availability.firstReleased)) {
    fail('availability release timestamps are inconsistent');
  }

  const requestUrl = new URL('https://comtradeapi.un.org/public/v1/preview/' +
    encodeURIComponent(typeCode) + '/' + encodeURIComponent(freqCode) + '/' +
    encodeURIComponent(expected.clCode || expected.classificationSearchCode || 'HS'));
  for (const key of ['reporterCode', 'period', 'partnerCode', 'cmdCode', 'flowCode']) {
    requestUrl.searchParams.set(key, String(expected[key]));
  }

  // Candidate only: no ingestion, storage, or publication permission is granted here.
  return {
    status: 'validated_candidate_only',
    publishable: false,
    query: {
      typeCode,
      freqCode,
      clCode: expected.clCode || expected.classificationSearchCode || 'HS',
      reporterCode: numeric(row.reporterCode),
      period: String(row.period),
      partnerCode: numeric(row.partnerCode),
      flowCode: String(row.flowCode),
      cmdCode: String(row.cmdCode),
      classificationSearchCode: row.classificationSearchCode || null,
      classificationCode: row.classificationCode
    },
    raw: {
      primaryValue,
      currency: note.currency,
      tradeDirection,
      conversionFactor,
      valuationBasis,
      partnerCountryInterpretation,
      isAggregate: row.isAggregate,
      isReported: row.isReported
    },
    sourceVintage: {
      datasetCode: String(availability.datasetCode),
      totalRecords,
      datasetChecksum,
      firstReleased: availability.firstReleased,
      lastReleased: availability.lastReleased
    },
    provenance: {
      publicationDate: note.publicationDate,
      publicationNotes,
      retrievedAt,
      source: 'UN Comtrade Public Preview API',
      sourceUrl: requestUrl.toString()
    }
  };
}

module.exports = { parseUnComtradeCandidate, parseComtradeApiJson };
