const fs = require('node:fs');
const path = require('node:path');
const { rebuildDatabase } = require('../server/db');

const ORDER_CSV = `order_id,customer_phone,customer_name,created_at,status,courier,awb,pincode,items,total,shipped_at
DB10231,9876500011,Asha R,2026-11-20T10:12:00,shipped,Delhivery,DL883201,560034,"Cold Brew 6-pack x1",540,2026-11-21T10:00:00
DB10232,9876500022,Rohit K,2026-11-21T14:40:00,delivered,BlueDart,BD772110,400050,"Beans 250g x2",798,2026-11-22T10:00:00
DB10233,9876500011,Asha R,2026-11-25T09:05:00,packed,,,560034,"Instant Coffee x3",747,
DB10234,9876500033,Meera S,2026-11-18T18:22:00,returned,Delhivery,DL883355,110017,"Cold Brew 6-pack x1",540,2026-11-19T10:00:00
`;

const TICKET_CSV = `ticket_id,customer_phone,created_at,channel,message,status
T501,9876500011,2026-11-26T11:00:00,whatsapp,"where is my order??",open
T502,9876500033,2026-11-26T12:30:00,email,"I never got my coffee, refund please",open
T503,9876500011,2026-11-27T09:00:00,email,"any update?",open
`;

function createFixtureDatabase(directory) {
  const databasePath = path.join(directory, 'test.db');
  const ordersPath = path.join(directory, 'orders.csv');
  const ticketsPath = path.join(directory, 'tickets.csv');
  fs.writeFileSync(ordersPath, ORDER_CSV);
  fs.writeFileSync(ticketsPath, TICKET_CSV);

  rebuildDatabase({ databasePath, ordersPath, ticketsPath });
  return databasePath;
}

module.exports = { createFixtureDatabase };
