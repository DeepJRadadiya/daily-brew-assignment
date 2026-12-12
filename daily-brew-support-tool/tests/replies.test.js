const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { after, before, test } = require('node:test');
const { once } = require('node:events');
const Database = require('better-sqlite3');
const { getFlags, getReferenceDate } = require('../server/flags');
const { createApp } = require('../server');
const { createSuggestedReply } = require('../server/replies');
const { createFixtureDatabase } = require('./fixture-db');

const REFERENCE_DATE = '2026-12-11';

let previousReferenceDate;
let temporaryDirectory;
let database;
let server;
let baseUrl;

function makeOrder(overrides = {}) {
  return {
    order_id: 'DB10001',
    status: 'shipped',
    courier: 'Delhivery',
    awb: 'DL10001',
    shipped_at: '2026-12-03T10:00:00',
    ...overrides,
  };
}

before(async () => {
  previousReferenceDate = process.env.REFERENCE_DATE;
  process.env.REFERENCE_DATE = REFERENCE_DATE;

  temporaryDirectory = fs.mkdtempSync(path.join(os.tmpdir(), 'daily-brew-tickets-'));
  const databasePath = createFixtureDatabase(temporaryDirectory);
  const writableDatabase = new Database(databasePath);
  writableDatabase
    .prepare(
      `INSERT INTO tickets (
        ticket_id, customer_phone, created_at, channel, message, status
      ) VALUES (?, ?, ?, ?, ?, ?)`,
    )
    .run('T504', '9000000999', '2026-11-28T10:00:00', 'email', 'Order lookup', 'open');
  writableDatabase
    .prepare(
      `INSERT INTO tickets (
        ticket_id, customer_phone, created_at, channel, message, status
      ) VALUES (?, ?, ?, ?, ?, ?)`,
    )
    .run('T505', '9876500011', '2026-11-29T10:00:00', 'email', 'Closed ticket', 'closed');
  writableDatabase.close();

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
  if (previousReferenceDate === undefined) {
    delete process.env.REFERENCE_DATE;
  } else {
    process.env.REFERENCE_DATE = previousReferenceDate;
  }
});

test('packed reply says the order has not shipped', () => {
  assert.equal(
    createSuggestedReply(makeOrder({ status: 'packed' }), [], REFERENCE_DATE),
    'Your order has not shipped yet.',
  );
});

test('processing reply says the order is being processed', () => {
  assert.equal(
    createSuggestedReply(makeOrder({ status: 'processing' }), [], REFERENCE_DATE),
    'Your order is being processed. Our team will check its status.',
  );
});

test('shipped reply includes courier and AWB', () => {
  assert.equal(
    createSuggestedReply(makeOrder(), [], REFERENCE_DATE),
    'Your order has shipped. Courier: Delhivery; AWB: DL10001.',
  );
});

test('delivered reply asks the customer to confirm receipt', () => {
  assert.equal(
    createSuggestedReply(makeOrder({ status: 'delivered' }), [], REFERENCE_DATE),
    'The order shows as delivered. Could you please confirm you received it?',
  );
});

test('returned reply says the team will check what happened', () => {
  assert.equal(
    createSuggestedReply(makeOrder({ status: 'returned' }), [], REFERENCE_DATE),
    'The order shows as returned. Our team will check what happened.',
  );
});

test('cancelled reply offers a review without promising a refund', () => {
  const reply = createSuggestedReply(
    makeOrder({ status: 'cancelled' }),
    [],
    REFERENCE_DATE,
  );
  assert.equal(
    reply,
    'The order shows as cancelled. Our team can review this further.',
  );
  assert(!reply.toLowerCase().includes('refund'));
});

test('ticket without orders gets a safe order lookup reply', () => {
  assert.equal(
    createSuggestedReply(null, [], REFERENCE_DATE),
    "I couldn't find an order linked to this ticket. Could you share your order ID?",
  );
});

test('reply mentions a different late order in one additional sentence', () => {
  const latestOrder = makeOrder({
    order_id: 'DB10002',
    status: 'packed',
    shipped_at: '',
  });
  const lateOrder = makeOrder({ order_id: 'DB10001' });

  assert.equal(
    createSuggestedReply(latestOrder, [latestOrder, lateOrder], REFERENCE_DATE),
    'Your order has not shipped yet. I also see order DB10001 is still marked as shipped more than 7 days ago.',
  );
});

test('late shipment flag excludes exactly 7 days and includes 8 days', () => {
  const exactlySevenDays = makeOrder({
    order_id: 'DB-SEVEN',
    shipped_at: '2026-12-04T23:59:59',
  });
  const eightDays = makeOrder({
    order_id: 'DB-EIGHT',
    shipped_at: '2026-12-03T23:59:59',
  });

  assert.deepEqual(
    getFlags([exactlySevenDays, eightDays], 2, REFERENCE_DATE),
    {
      lateShippedOrderIds: ['DB-EIGHT'],
      multipleOpenTickets: true,
    },
  );
});

test('only orders still marked shipped can trigger the late flag', () => {
  const returnedOrder = makeOrder({
    status: 'returned',
    shipped_at: '2026-11-01T10:00:00',
  });
  assert.deepEqual(getFlags([returnedOrder], 1, REFERENCE_DATE), {
    lateShippedOrderIds: [],
    multipleOpenTickets: false,
  });
});

test('REFERENCE_DATE uses the environment value and defaults to today', () => {
  assert.equal(getReferenceDate(), REFERENCE_DATE);

  const configuredDate = process.env.REFERENCE_DATE;
  delete process.env.REFERENCE_DATE;
  try {
    assert.equal(getReferenceDate(), new Date().toISOString().slice(0, 10));
  } finally {
    process.env.REFERENCE_DATE = configuredDate;
  }
});

test('GET /api/tickets includes only open tickets, latest orders, replies, and flags', async () => {
  const response = await fetch(`${baseUrl}/api/tickets`);
  assert.equal(response.status, 200);
  const tickets = await response.json();
  assert.equal(tickets.length, 4);

  const ashaTicket = tickets.find((ticket) => ticket.ticket_id === 'T501');
  assert.equal(ashaTicket.latestOrder.order_id, 'DB10233');
  assert.equal(ashaTicket.suggestedReply, 'Your order has not shipped yet. I also see order DB10231 is still marked as shipped more than 7 days ago.');
  assert.deepEqual(ashaTicket.flags, {
    lateShippedOrderIds: ['DB10231'],
    multipleOpenTickets: true,
  });

  const meeraTicket = tickets.find((ticket) => ticket.ticket_id === 'T502');
  assert.equal(meeraTicket.latestOrder.order_id, 'DB10234');
  assert.equal(
    meeraTicket.suggestedReply,
    'The order shows as returned. Our team will check what happened.',
  );
  assert(!meeraTicket.suggestedReply.toLowerCase().includes('refund'));

  const noOrderTicket = tickets.find((ticket) => ticket.ticket_id === 'T504');
  assert.equal(noOrderTicket.latestOrder, null);
  assert.equal(
    noOrderTicket.suggestedReply,
    "I couldn't find an order linked to this ticket. Could you share your order ID?",
  );
  assert.deepEqual(noOrderTicket.flags, {
    lateShippedOrderIds: [],
    multipleOpenTickets: false,
  });
});
