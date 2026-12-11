const fs = require('node:fs');
const path = require('node:path');

const ORDER_COUNT = 1000;
const FIRST_GENERATED_ID = 20001;
const START_DATE = Date.UTC(2026, 10, 1);
const MAX_DAY_OFFSET = 40;
const DAY_MS = 24 * 60 * 60 * 1000;

let randomState = 20261211;

function random() {
  randomState ^= randomState << 13;
  randomState ^= randomState >>> 17;
  randomState ^= randomState << 5;
  return (randomState >>> 0) / 0x100000000;
}

function randomInt(minimum, maximum) {
  return Math.floor(random() * (maximum - minimum + 1)) + minimum;
}

function formatTimestamp(date) {
  return date.toISOString().slice(0, 19);
}

function csvValue(value) {
  const text = String(value);
  return /[",\r\n]/.test(text)
    ? `"${text.replace(/"/g, '""')}"`
    : text;
}

function createOrderRow(index) {
  const isFirst = index === 1;
  const isLast = index === ORDER_COUNT - 4;
  const dayOffset = isFirst
    ? 0
    : isLast
      ? MAX_DAY_OFFSET
      : randomInt(0, MAX_DAY_OFFSET);
  const createdDate = new Date(START_DATE + dayOffset * DAY_MS);
  createdDate.setUTCHours(randomInt(8, 11), randomInt(0, 59), 0, 0);

  const statusOptions = [
    'packed',
    'shipped',
    'shipped',
    'shipped',
    'delivered',
    'delivered',
    'returned',
  ];
  const status = isFirst
    ? 'shipped'
    : isLast
      ? 'packed'
      : statusOptions[randomInt(0, statusOptions.length - 1)];
  const isPacked = status === 'packed';
  const customerNumber = randomInt(1, 100);
  const quantity = randomInt(1, 4);
  const shippedDate = new Date(
    START_DATE +
      Math.min(dayOffset + (isFirst ? 1 : randomInt(0, 2)), MAX_DAY_OFFSET) *
        DAY_MS,
  );
  shippedDate.setUTCHours(randomInt(12, 18), randomInt(0, 59), 0, 0);

  const fields = [
    `DB${FIRST_GENERATED_ID + index - 1}`,
    `900000${String(customerNumber).padStart(4, '0')}`,
    `Synthetic Customer ${String(customerNumber).padStart(3, '0')}`,
    formatTimestamp(createdDate),
    status,
    isPacked ? '' : randomInt(0, 1) === 0 ? 'Delhivery' : 'BlueDart',
    isPacked ? '' : `AWB${String(index).padStart(6, '0')}`,
    String(randomInt(100000, 999999)),
    `Synthetic coffee x${quantity}`,
    String(randomInt(300, 1800)),
    isPacked ? '' : formatTimestamp(shippedDate),
  ];

  return fields.map(csvValue).join(',');
}

function generateOrders() {
  const ordersPath = path.join(__dirname, '..', 'data', 'orders.csv');
  const existingRows = fs.readFileSync(ordersPath, 'utf8').trimEnd().split(/\r?\n/);
  const header = existingRows[0];
  const sampleRows = existingRows.slice(0, 5);

  if (
    header !==
    'order_id,customer_phone,customer_name,created_at,status,courier,awb,pincode,items,total,shipped_at'
  ) {
    throw new Error('Unexpected orders.csv header.');
  }
  if (sampleRows.length !== 5) {
    throw new Error('orders.csv must contain the header and four sample orders.');
  }

  const generatedRows = [];
  for (let index = 1; index <= ORDER_COUNT - 4; index += 1) {
    generatedRows.push(createOrderRow(index));
  }

  const allRows = [...sampleRows, ...generatedRows];
  if (allRows.length !== ORDER_COUNT + 1) {
    throw new Error(`Expected ${ORDER_COUNT} orders, got ${allRows.length - 1}.`);
  }

  fs.writeFileSync(ordersPath, `${allRows.join('\n')}\n`);
}

generateOrders();
