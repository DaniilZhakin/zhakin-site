#!/usr/bin/env node
'use strict';

// Isolated contract parser for UN Comtrade Preview API.
// This module does not fetch, publish, or write observations. Test fixtures are synthetic.
const ISO_CURRENCY = /^[A-Z]{3}$/;
const ISO_DATE_TIME = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?$/;

function fail(message) {
  throw new Error('UN Comtrade: ' + message);
}

function numeric(value) {
  if (value === null || value === undefined || value === '') return null;
  const result = Number(value);
  return Number.isFinite(result) ? result : null;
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

function parseUnComtradeCandidate(previewPayload, metadataPayload, expected, retrievedAt) {
  validateExpected(expected);
  if (typeof retrievedAt !== 'string' || !Number.isFinite(Date.parse(retrievedAt))) {
    fail('retrievedAt must be a valid timestamp');
  }

  const previewRows = validateEnvelope(previewPayload, 'preview');
  if (previewRows.length !== 1) fail('preview must contain exactly one aggregate record');
  const row = previewRows[0];
  if (!row || typeof row !== 'object') fail('preview record must be an object');

  assertIdentity(row, expected, [
    'reporterCode', 'period', 'partnerCode', 'flowCode', 'cmdCode'
  ], 'preview');
  if (String(row.typeCode) !== String(expected.typeCode || 'C')) fail('preview identity mismatch for typeCode');
  if (String(row.freqCode) !== String(expected.freqCode || 'A')) fail('preview identity mismatch for freqCode');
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
    String(dataset.period) === String(expected.period)
  );
  if (matchingDatasets.length !== 1) fail('metadata must identify exactly one matching reporter-period dataset');

  const dataset = matchingDatasets[0];
  if (String(dataset.typeCode) !== String(expected.typeCode || 'C') ||
      String(dataset.freqCode) !== String(expected.freqCode || 'A')) {
    fail('metadata trade type/frequency mismatch');
  }
  const notes = Array.isArray(dataset.notes) ? dataset.notes : [];
  const matchingNotes = notes.filter((note) =>
    note && String(note.reporterCode) === String(expected.reporterCode) &&
    String(note.period) === String(expected.period)
  );
  if (matchingNotes.length !== 1) fail('metadata must contain exactly one matching publication note');

  const note = matchingNotes[0];
  if (String(note.classificationCode) !== String(row.classificationCode)) {
    fail('metadata classification does not match preview classification');
  }
  if (typeof note.currency !== 'string' || !ISO_CURRENCY.test(note.currency)) {
    fail('metadata currency is missing or invalid');
  }
  const exportConvFactor = numeric(note.exportConvFactor);
  if (exportConvFactor === null || exportConvFactor <= 0) fail('metadata export conversion factor is invalid');
  if (typeof note.exportValuation !== 'string' || !note.exportValuation.trim()) {
    fail('metadata export valuation basis is missing');
  }
  if (typeof note.exportPartnerCountry !== 'string' || !note.exportPartnerCountry.trim()) {
    fail('metadata export partner interpretation is missing');
  }
  if (typeof note.publicationDate !== 'string' || !Number.isFinite(Date.parse(note.publicationDate))) {
    fail('metadata publicationDate is missing or invalid');
  }

  // A validated candidate is intentionally not a publishable observation.
  // Availability checksum/release checks and independent live verification remain separate gates.
  return {
    status: 'validated_candidate_only',
    publishable: false,
    query: {
      typeCode: String(row.typeCode),
      freqCode: String(row.freqCode),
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
      exportConvFactor,
      exportValuation: note.exportValuation,
      exportPartnerCountry: note.exportPartnerCountry
    },
    provenance: {
      publicationDate: note.publicationDate,
      retrievedAt,
      source: 'UN Comtrade Public Preview API',
      sourceUrl: 'https://comtradeapi.un.org/public/v1/preview/C/A/HS'
    }
  };
}

module.exports = { parseUnComtradeCandidate };
