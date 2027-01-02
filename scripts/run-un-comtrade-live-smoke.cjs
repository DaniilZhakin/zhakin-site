#!/usr/bin/env node
'use strict';

// Read-only live smoke test for the bounded UN Comtrade collector.
// Two directions × three sequential public GETs; no persistence or publication.
const assert = require('node:assert/strict');
const { collectUnComtradeDryRun } = require('./collect-un-comtrade-dry-run.cjs');

const baseQuery = {
  reporterCode: 36,
  period: '2023',
  partnerCode: 0,
  cmdCode: 'TOTAL',
  typeCode: 'C',
  freqCode: 'A',
  clCode: 'HS',
  classificationSearchCode: 'HS'
};

async function runDirection(flowCode) {
  const report = await collectUnComtradeDryRun({ ...baseQuery, flowCode });
  assert.equal(report.mode, 'dry_run');
  assert.equal(report.requestsMade, 3, flowCode + ': request count');
  assert.equal(report.writesPerformed, 0, flowCode + ': writes performed');
  assert.equal(report.publicationAttempted, false, flowCode + ': publication attempted');
  assert.equal(report.candidate.status, 'validated_candidate_only');
  assert.equal(report.candidate.publishable, false);
  assert.equal(report.candidate.raw.isAggregate, true);
  assert.equal(report.candidate.raw.isReported, false,
    flowCode + ': source no longer reports isReported=false; stop for manual review');
  assert.match(report.candidate.sourceVintage.datasetCode, /^\d{17}$/,
    flowCode + ': datasetCode was not preserved as a 17-digit string');
  assert.ok(Number.isInteger(report.candidate.sourceVintage.totalRecords));
  assert.ok(Number.isInteger(report.candidate.sourceVintage.datasetChecksum));

  return {
    flowCode,
    reporterCode: report.candidate.query.reporterCode,
    period: report.candidate.query.period,
    classificationCode: report.candidate.query.classificationCode,
    primaryValue: report.candidate.raw.primaryValue,
    currency: report.candidate.raw.currency,
    tradeDirection: report.candidate.raw.tradeDirection,
    valuationBasis: report.candidate.raw.valuationBasis,
    partnerCountryInterpretation: report.candidate.raw.partnerCountryInterpretation,
    isAggregate: report.candidate.raw.isAggregate,
    isReported: report.candidate.raw.isReported,
    datasetCode: report.candidate.sourceVintage.datasetCode,
    totalRecords: report.candidate.sourceVintage.totalRecords,
    datasetChecksum: report.candidate.sourceVintage.datasetChecksum,
    requestsMade: report.requestsMade,
    writesPerformed: report.writesPerformed,
    publishable: report.candidate.publishable
  };
}

async function main() {
  const exportResult = await runDirection('X');
  const importResult = await runDirection('M');
  assert.equal(exportResult.tradeDirection, 'export');
  assert.equal(importResult.tradeDirection, 'import');
  assert.equal(exportResult.datasetCode, importResult.datasetCode,
    'export/import must resolve to the same reporter-period dataset vintage');
  assert.equal(exportResult.totalRecords, importResult.totalRecords);
  assert.equal(exportResult.datasetChecksum, importResult.datasetChecksum);

  process.stdout.write(JSON.stringify({
    status: 'LIVE_READ_ONLY_SMOKE_PASS',
    totalRequests: exportResult.requestsMade + importResult.requestsMade,
    totalWrites: 0,
    publicationAttempted: false,
    ingestionAuthorized: false,
    publicationAuthorized: false,
    results: [exportResult, importResult]
  }, null, 2) + String.fromCharCode(10));
}

main().catch((error) => {
  process.stderr.write(String(error && error.stack || error) + String.fromCharCode(10));
  process.exitCode = 1;
});
