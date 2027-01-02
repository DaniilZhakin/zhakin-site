const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const source = fs.readFileSync(
  path.join(__dirname, "../assets/js/wallet-markets.js"),
  "utf8"
);

test("safeNumber preserves missing values and accepts numeric zero", () => {
  const match = source.match(/const safeNumber = \(value\) => \{[\s\S]*?\n  \};/);
  assert.ok(match, "safeNumber implementation must exist");
  const safeNumber = vm.runInNewContext(
    `(${match[0].replace(/^const safeNumber = /, "").replace(/;$/, "")})`
  );

  assert.equal(safeNumber(null), null);
  assert.equal(safeNumber(undefined), null);
  assert.equal(safeNumber(""), null);
  assert.equal(safeNumber("   "), null);
  assert.equal(safeNumber("0"), 0);
  assert.equal(safeNumber(0), 0);
  assert.equal(safeNumber("12.5"), 12.5);
  assert.equal(safeNumber("not-a-number"), null);
  assert.equal(safeNumber(Infinity), null);
});

test("Bybit missing 24h percentage remains null, not zero", () => {
  assert.match(
    source,
    /const changeRaw = safeNumber\(q\.price24hPcnt\);\s*return \{[^}]*change: changeRaw === null \? null : changeRaw \* 100/
  );
});


test("failed market sources clear their old data instead of displaying stale values", () => {
  const match = source.match(/const applyRefreshResults = \(target, outcomes\) => \{[\\s\\S]*?\\n  \};/);
  assert.ok(match, "refresh result application must be isolated for deterministic testing");
  const applyRefreshResults = vm.runInNewContext(
    `(${match[0].replace(/^const applyRefreshResults = /, "").replace(/;$/, "")})`
  );

  const state = {
    quotes: [{ base: "BTC", price: 100 }],
    fx: [{ source: "Банк России", rows: [{ code: "USD", value: 90 }] }]
  };
  const freshQuotes = [{ base: "ETH", price: 200 }];

  applyRefreshResults(state, [
    { status: "fulfilled", value: freshQuotes },
    { status: "rejected", reason: new Error("FX source unavailable") }
  ]);
  assert.equal(state.quotes[0].base, "ETH");
  assert.equal(state.fx.length, 0);

  applyRefreshResults(state, [
    { status: "rejected", reason: new Error("Crypto sources unavailable") },
    { status: "rejected", reason: new Error("FX sources unavailable") }
  ]);
  assert.equal(state.quotes.length, 0);
  assert.equal(state.fx.length, 0);
});
