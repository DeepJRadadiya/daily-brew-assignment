const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { after, before, test } = require('node:test');
const { once } = require('node:events');
const Database = require('better-sqlite3');
const { rebuildDatabase } = require('../server/db');
const { createApp } = require('../server');
const { searchOrders } = require('../server/search');

const projectDataDirectory = path.join(__dirname, '..', 'data');
const expectedAshaOrders = ['DB10233', 'DB10231'];

let temporaryDirectory;
let database;
let server;
let baseUrl;

before(async () => {
  temporaryDirectory = fs.mkdtempSync(path.join(os.tmpdir(), 'daily-brew-search-'));
  const databasePath = path.join(temporaryDirectory, 'test.db');
  rebuildDatabase({
    databasePath,
    ordersPath: path.join(projectDataDirectory, 'orders.csv'),
    ticketsPath: path.join(projectDataDirectory, 'tickets.csv'),
  });

  database = new Database(databasePath, { readonly: true });
  server = createApp(database).listen(0);
  await once(server, 'listening');
  baseUrl = `http://127.0.0.1:${server.address().port}`;
});

after(async () => {
  if (server) {
    await new Promise((resolve, reject) => {
      server.close((error) => (error ? reject(error) : resolve()));
    });
  }
  if (database) {
    database.close();
  }
  if (temporaryDirectory) {
    fs.rmSync(temporaryDirectory, { recursive: true, force: true });
  }
});

test('phone search returns all matching orders newest first', () => {
  const orders = searchOrders(database, ' 9876500011 ');
  assert.deepEqual(
    orders.map((order) => order.order_id),
    expectedAshaOrders,
  );
});

test('phone search accepts +91 and spaces', () => {
  const orders = searchOrders(database, ' +91 98765 00011 ');
  assert.deepEqual(
    orders.map((order) => order.order_id),
    expectedAshaOrders,
  );
});

test('order ID search ignores case and returns the customer orders', () => {
  const orders = searchOrders(database, ' db10231 ');
  assert.deepEqual(
    orders.map((order) => order.order_id),
    expectedAshaOrders,
  );
});

test('AWB search ignores case and returns the customer orders', () => {
  const orders = searchOrders(database, ' dl883201 ');
  assert.deepEqual(
    orders.map((order) => order.order_id),
    expectedAshaOrders,
  );
});

test('unknown search values return no orders', () => {
  assert.deepEqual(searchOrders(database, 'DB99999'), []);
  assert.deepEqual(searchOrders(database, 'DB1023'), []);
});

test('empty search values return no orders', () => {
  assert.deepEqual(searchOrders(database, '   '), []);
  assert.deepEqual(searchOrders(database, undefined), []);
});

test('GET /api/search responds with matching orders', async () => {
  const response = await fetch(
    `${baseUrl}/api/search?q=${encodeURIComponent(' +91 9876500011 ')}`,
  );
  assert.equal(response.status, 200);
  const orders = await response.json();
  assert.deepEqual(
    orders.map((order) => order.order_id),
    expectedAshaOrders,
  );

  const emptyResponse = await fetch(`${baseUrl}/api/search?q=`);
  assert.equal(emptyResponse.status, 200);
  assert.deepEqual(await emptyResponse.json(), []);
});

test('database rebuild imports tickets and creates the required indexes', () => {
  assert.equal(database.prepare('SELECT COUNT(*) AS count FROM tickets').get().count, 3);

  const indexNames = database
    .prepare("PRAGMA index_list('orders')")
    .all()
    .map((index) => index.name);
  assert(indexNames.includes('idx_orders_customer_phone_created_at'));
  assert(indexNames.includes('idx_orders_awb'));
});
