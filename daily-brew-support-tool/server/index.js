const express = require('express');
const Database = require('better-sqlite3');
const { DEFAULT_DATABASE_PATH } = require('./db');
const { getFlags, getReferenceDate } = require('./flags');
const { createSuggestedReply } = require('./replies');
const { searchOrders } = require('./search');

function createApp(database = new Database(DEFAULT_DATABASE_PATH, {
  fileMustExist: true,
  readonly: true,
})) {
  const app = express();

  app.get('/api/search', (request, response) => {
    const query = request.query.q;
    if (query !== undefined && typeof query !== 'string') {
      response.status(400).json({ error: 'Query parameter q must be a single string.' });
      return;
    }

    response.json(searchOrders(database, query));
  });

  app.get('/api/tickets', (request, response) => {
    const referenceDate = getReferenceDate();
    const openTickets = database
      .prepare('SELECT * FROM tickets WHERE status = ? ORDER BY created_at DESC, ticket_id DESC')
      .all('open');
    const ordersByPhone = database.prepare(
      `SELECT * FROM orders
       WHERE customer_phone = ?
       ORDER BY created_at DESC, order_id DESC`,
    );
    const openTicketCount = database.prepare(
      'SELECT COUNT(*) AS count FROM tickets WHERE customer_phone = ? AND status = ?',
    );

    response.json(
      openTickets.map((ticket) => {
        const customerOrders = ordersByPhone.all(ticket.customer_phone);
        const latestOrder = customerOrders[0] || null;
        const openCount = openTicketCount.get(ticket.customer_phone, 'open').count;

        return {
          ...ticket,
          latestOrder,
          suggestedReply: createSuggestedReply(
            latestOrder,
            customerOrders,
            referenceDate,
          ),
          flags: getFlags(customerOrders, openCount, referenceDate),
        };
      }),
    );
  });

  return app;
}

if (require.main === module) {
  const port = Number(process.env.PORT || 3000);
  createApp().listen(port, () => {
    console.log(`Support API listening on port ${port}`);
  });
}

module.exports = { createApp };
