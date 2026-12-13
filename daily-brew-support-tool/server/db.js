const fs = require('node:fs');
const path = require('node:path');
const Database = require('better-sqlite3');
const { parse } = require('csv-parse/sync');

const DATA_DIRECTORY = path.join(__dirname, '..', 'data');
const DEFAULT_DATABASE_PATH = path.join(DATA_DIRECTORY, 'support.db');

const ORDER_HEADERS = [
  'order_id',
  'customer_phone',
  'customer_name',
  'created_at',
  'status',
  'courier',
  'awb',
  'pincode',
  'items',
  'total',
  'shipped_at',
];
const TICKET_HEADERS = [
  'ticket_id',
  'customer_phone',
  'created_at',
  'channel',
  'message',
  'status',
];

function readCsvRows(filePath, expectedHeaders) {
  const rows = parse(fs.readFileSync(filePath), {
    bom: true,
    columns: true,
    skip_empty_lines: true,
  });

  if (rows.length === 0) {
    throw new Error(`${filePath} contains no data rows.`);
  }

  const actualHeaders = Object.keys(rows[0]);
  if (
    actualHeaders.length !== expectedHeaders.length ||
    !actualHeaders.every((header, index) => header === expectedHeaders[index])
  ) {
    throw new Error(`Unexpected CSV columns in ${filePath}.`);
  }

  return rows;
}

function rebuildDatabase(options = {}) {
  const databasePath = options.databasePath || DEFAULT_DATABASE_PATH;
  const ordersPath = options.ordersPath || path.join(DATA_DIRECTORY, 'orders.csv');
  const ticketsPath = options.ticketsPath || path.join(DATA_DIRECTORY, 'tickets.csv');
  const orders = readCsvRows(ordersPath, ORDER_HEADERS);
  const tickets = readCsvRows(ticketsPath, TICKET_HEADERS);

  fs.mkdirSync(path.dirname(databasePath), { recursive: true });

  const database = new Database(databasePath);
  const rebuild = database.transaction(() => {
    database.exec(`
      DROP TABLE IF EXISTS tickets;
      DROP TABLE IF EXISTS orders;

      CREATE TABLE orders (
        order_id TEXT COLLATE NOCASE PRIMARY KEY,
        customer_phone TEXT NOT NULL,
        customer_name TEXT NOT NULL,
        created_at TEXT NOT NULL,
        status TEXT NOT NULL,
        courier TEXT NOT NULL,
        awb TEXT COLLATE NOCASE NOT NULL,
        pincode TEXT NOT NULL,
        items TEXT NOT NULL,
        total INTEGER NOT NULL,
        shipped_at TEXT NOT NULL
      );

      CREATE INDEX idx_orders_customer_phone_created_at
        ON orders(customer_phone, created_at);
      CREATE INDEX idx_orders_awb ON orders(awb);

      CREATE TABLE tickets (
        ticket_id TEXT PRIMARY KEY,
        customer_phone TEXT NOT NULL,
        created_at TEXT NOT NULL,
        channel TEXT NOT NULL,
        message TEXT NOT NULL,
        status TEXT NOT NULL
      );
    `);

    const insertOrder = database.prepare(`
      INSERT INTO orders (
        order_id, customer_phone, customer_name, created_at, status,
        courier, awb, pincode, items, total, shipped_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    for (const order of orders) {
      insertOrder.run(
        order.order_id,
        order.customer_phone,
        order.customer_name,
        order.created_at,
        order.status,
        order.courier,
        order.awb,
        order.pincode,
        order.items,
        order.total,
        order.shipped_at,
      );
    }

    const insertTicket = database.prepare(`
      INSERT INTO tickets (
        ticket_id, customer_phone, created_at, channel, message, status
      ) VALUES (?, ?, ?, ?, ?, ?)
    `);
    for (const ticket of tickets) {
      insertTicket.run(
        ticket.ticket_id,
        ticket.customer_phone,
        ticket.created_at,
        ticket.channel,
        ticket.message,
        ticket.status,
      );
    }
  });

  try {
    rebuild();
  } finally {
    database.close();
  }

  return { databasePath, orders: orders.length, tickets: tickets.length };
}

if (require.main === module) {
  const result = rebuildDatabase();
  console.log(
    `Rebuilt ${result.orders} orders and ${result.tickets} tickets in ${result.databasePath}`,
  );
}

module.exports = { DEFAULT_DATABASE_PATH, rebuildDatabase };
