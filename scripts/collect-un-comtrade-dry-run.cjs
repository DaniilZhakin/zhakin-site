#!/usr/bin/env node
'use strict';

// Bounded UN Comtrade dry-run collector.
// Performs exactly three sequential public GET requests and returns a validated
// candidate in memory. It never writes files, commits data, or publishes observations.
const { parseUnComtradeCandidate, parseComtradeApiJson } = require('./parse-un-comtrade-preview.cjs');

const API_ORIGIN = 'https://comtradeapi.un.org';
const MAX_RESPONSE_BYTES = 1024 * 1024;
const DEFAULT_TIMEOUT_MS = 8000;

function fail(message) {
  throw new Error('UN Comtrade dry-run: ' + message);
}

function validateQuery(query) {
  if (!query || typeof query !== 'object') fail('query object is required');
  const required = ['reporterCode', 'period', 'partnerCode', 'flowCode', 'cmdCode'];
  for (const key of required) {
    if (query[key] === undefined || query[key] === null || String(query[key]).trim() === '') {
      fail('missing query field ' + key);
    }
  }
  const reporterCode = Number(query.reporterCode);
  const partnerCode = Number(query.partnerCode);
  if (!Number.isInteger(reporterCode) || reporterCode <= 0) fail('reporterCode must be a positive integer');
  if (!Number.isInteger(partnerCode) || partnerCode < 0) fail('partnerCode must be a non-negative integer');
  if (!/^\d{4}$/.test(String(query.period))) fail('period must be a four-digit year');
  if (!['M', 'X', 'RX', 'RM', 'MIP', 'XIP', 'MOP', 'XOP', 'MIF', 'XIF', 'DX', 'FM'].includes(String(query.flowCode))) fail('flowCode is not supported by the public API');
  if (!/^[A-Z0-9]{1,6}$/.test(String(query.cmdCode))) fail('cmdCode contains unsupported characters');
  const typeCode = String(query.typeCode || 'C');
  const freqCode = String(query.freqCode || 'A');
  const clCode = String(query.clCode || query.classificationSearchCode || 'HS');
  if (!['C', 'S'].includes(typeCode)) fail('typeCode must be C or S');
  if (!['A', 'M'].includes(freqCode)) fail('freqCode must be A or M');
  if (!/^[A-Z0-9]{2,4}$/.test(clCode)) fail('classification code contains unsupported characters');
  return {
    ...query,
    reporterCode,
    partnerCode,
    period: String(query.period),
    flowCode: String(query.flowCode),
    cmdCode: String(query.cmdCode),
    typeCode,
    freqCode,
    clCode,
    classificationSearchCode: query.classificationSearchCode || clCode
  };
}

function buildRequestUrls(input) {
  const query = validateQuery(input);
  const basePath = '/public/v1/';
  const root = API_ORIGIN + basePath;
  const preview = new URL(root + 'preview/' + query.typeCode + '/' + query.freqCode + '/' + query.clCode);
  for (const key of ['reporterCode', 'period', 'partnerCode', 'flowCode', 'cmdCode']) {
    preview.searchParams.set(key, String(query[key]));
  }
  // The official API documents no query filters for these two endpoints;
  // fetch their bounded public responses and select the exact dataset locally.
  const metadata = new URL(root + 'getMetadata/' + query.typeCode + '/' + query.freqCode + '/' + query.clCode);
  const availability = new URL(root + 'getDA/' + query.typeCode + '/' + query.freqCode + '/' + query.clCode);
  return { preview: preview.toString(), metadata: metadata.toString(), availability: availability.toString() };
}

async function readResponseTextLimited(response, label) {
  const contentLength = response.headers && typeof response.headers.get === 'function'
    ? response.headers.get('content-length')
    : null;
  if (contentLength !== null && contentLength !== undefined && /^\\d+$/.test(String(contentLength)) &&
      Number(contentLength) > MAX_RESPONSE_BYTES) {
    fail(label + ' response exceeds the 1 MiB dry-run limit');
  }

  // Enforce the cap while consuming the network stream, rather than after
  // response.text() has already buffered an unbounded body in memory.
  if (response.body && typeof response.body.getReader === 'function') {
    const reader = response.body.getReader();
    const chunks = [];
    let totalBytes = 0;
    try {
      while (true) {
        const part = await reader.read();
        if (part.done) break;
        const chunk = part.value instanceof Uint8Array
          ? part.value
          : new Uint8Array(part.value);
        totalBytes += chunk.byteLength;
        if (totalBytes > MAX_RESPONSE_BYTES) {
          try { await reader.cancel(); } catch (_) { /* best-effort cancellation */ }
          fail(label + ' response exceeds the 1 MiB dry-run limit');
        }
        chunks.push(chunk);
      }
    } finally {
      reader.releaseLock();
    }
    const combined = new Uint8Array(totalBytes);
    let offset = 0;
    for (const chunk of chunks) {
      combined.set(chunk, offset);
      offset += chunk.byteLength;
    }
    return new TextDecoder('utf-8', { fatal: true }).decode(combined);
  }

  // Lightweight test doubles may expose text() only. Real Fetch Response
  // objects use the bounded streaming path above.
  if (typeof response.text !== 'function') fail(label + ' response body is unavailable');
  const text = await response.text();
  if (Buffer.byteLength(text, 'utf8') > MAX_RESPONSE_BYTES) {
    fail(label + ' response exceeds the 1 MiB dry-run limit');
  }
  return text;
}

async function requestJson(url, label, fetchImpl, timeoutMs) {
  const parsedUrl = new URL(url);
  if (parsedUrl.protocol !== 'https:' || parsedUrl.hostname !== 'comtradeapi.un.org') {
    fail('refusing non-official API host');
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetchImpl(url, {
      method: 'GET',
      headers: { accept: 'application/json' },
      redirect: 'error',
      signal: controller.signal
    });
    if (!response || !response.ok) {
      fail(label + ' request failed with HTTP ' + (response && response.status));
    }
    const text = await readResponseTextLimited(response, label);
    return parseComtradeApiJson(text, label);
  } catch (error) {
    if (error && error.name === 'AbortError') fail(label + ' request timed out');
    if (String(error && error.message || '').startsWith('UN Comtrade dry-run:')) throw error;
    fail(label + ' request could not be completed: ' + String(error && error.message || error));
  } finally {
    clearTimeout(timer);
  }
}

async function collectUnComtradeDryRun(input, options = {}) {
  const query = validateQuery(input);
  const fetchImpl = options.fetchImpl || globalThis.fetch;
  if (typeof fetchImpl !== 'function') fail('fetch implementation is unavailable');
  const timeoutMs = options.timeoutMs === undefined ? DEFAULT_TIMEOUT_MS : options.timeoutMs;
  if (!Number.isInteger(timeoutMs) || timeoutMs < 100 || timeoutMs > 30000) {
    fail('timeoutMs must be an integer from 100 to 30000');
  }
  const urls = buildRequestUrls(query);
  // Deliberately sequential: strict three-request ceiling and predictable API load.
  const preview = await requestJson(urls.preview, 'preview', fetchImpl, timeoutMs);
  const metadata = await requestJson(urls.metadata, 'metadata', fetchImpl, timeoutMs);
  const availability = await requestJson(urls.availability, 'availability', fetchImpl, timeoutMs);
  const retrievedAt = options.retrievedAt || new Date().toISOString();
  const candidate = parseUnComtradeCandidate(preview, metadata, availability, query, retrievedAt);
  return {
    mode: 'dry_run',
    requestsMade: 3,
    writesPerformed: 0,
    publicationAttempted: false,
    candidate
  };
}

function parseArgs(argv) {
  const values = {};
  for (const token of argv) {
    const match = /^--([a-zA-Z]+)=(.*)$/.exec(token);
    if (!match) fail('arguments must use --name=value form');
    values[match[1]] = match[2];
  }
  return values;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const report = await collectUnComtradeDryRun({
    reporterCode: args.reporter,
    period: args.period,
    partnerCode: args.partner,
    flowCode: args.flow,
    cmdCode: args.cmd,
    typeCode: args.type || 'C',
    freqCode: args.frequency || 'A',
    clCode: args.classification || 'HS',
    classificationSearchCode: args.classification || 'HS'
  });
  process.stdout.write(JSON.stringify(report, null, 2) + String.fromCharCode(10));
}

if (require.main === module) {
  main().catch((error) => {
    process.stderr.write(String(error.message || error) + String.fromCharCode(10));
    process.exitCode = 1;
  });
}

module.exports = { buildRequestUrls, collectUnComtradeDryRun, validateQuery };
