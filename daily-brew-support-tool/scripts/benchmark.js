const fs = require('node:fs');
const path = require('node:path');
const { performance } = require('node:perf_hooks');
const Database = require('better-sqlite3');
const { DEFAULT_DATABASE_PATH } = require('../server/db');
const { searchOrders } = require('../server/search');

const WARMUP_ITERATIONS = 1000;
const MEASURED_ITERATIONS = 5000;

function median(sortedValues) {
  const middle = Math.floor(sortedValues.length / 2);
  if (sortedValues.length % 2 === 0) {
    return (sortedValues[middle - 1] + sortedValues[middle]) / 2;
  }
  return sortedValues[middle];
}

function percentile(sortedValues, fraction) {
  return sortedValues[Math.ceil(sortedValues.length * fraction) - 1];
}

function findSearchCases(database) {
  const phone = database
    .prepare(
      `SELECT customer_phone
       FROM orders
       GROUP BY customer_phone
       ORDER BY COUNT(*) DESC, customer_phone
       LIMIT 1`,
    )
    .get();
  const orderId = database
    .prepare('SELECT order_id FROM orders ORDER BY order_id LIMIT 1')
    .get();
  const awb = database
    .prepare("SELECT awb FROM orders WHERE awb <> '' ORDER BY awb LIMIT 1")
    .get();

  if (!phone || !orderId || !awb) {
    throw new Error('The database must contain searchable orders and AWBs.');
  }

  return [
    { label: 'Phone search', query: phone.customer_phone },
    { label: 'Order ID search', query: orderId.order_id },
    { label: 'AWB search', query: awb.awb },
  ];
}

function measureSearch(database, query) {
  for (let index = 0; index < WARMUP_ITERATIONS; index += 1) {
    searchOrders(database, query);
  }

  const durations = [];
  let resultCount = 0;
  for (let index = 0; index < MEASURED_ITERATIONS; index += 1) {
    const startedAt = performance.now();
    resultCount = searchOrders(database, query).length;
    durations.push(performance.now() - startedAt);
  }

  durations.sort((left, right) => left - right);
  return {
    resultCount,
    average: durations.reduce((sum, duration) => sum + duration, 0) / durations.length,
    median: median(durations),
    p95: percentile(durations, 0.95),
  };
}

function main() {
  const databasePath = path.resolve(process.argv[2] || DEFAULT_DATABASE_PATH);
  if (!fs.existsSync(databasePath)) {
    throw new Error(`Database not found: ${databasePath}. Build it from the CSV files first.`);
  }

  const database = new Database(databasePath, {
    fileMustExist: true,
    readonly: true,
  });
  try {
    console.log(`Warmups: ${WARMUP_ITERATIONS}; measured iterations: ${MEASURED_ITERATIONS}`);
    for (const searchCase of findSearchCases(database)) {
      const result = measureSearch(database, searchCase.query);
      console.log(
        `${searchCase.label}: ${result.resultCount} rows; ` +
          `average ${result.average.toFixed(4)} ms; ` +
          `median ${result.median.toFixed(4)} ms; ` +
          `p95 ${result.p95.toFixed(4)} ms`,
      );
    }
  } finally {
    database.close();
  }
}

if (require.main === module) {
  main();
}

module.exports = { main, measureSearch, median, percentile };
