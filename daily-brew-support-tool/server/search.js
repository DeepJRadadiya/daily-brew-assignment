function normalizeQuery(query) {
  if (typeof query !== 'string') {
    return null;
  }

  const trimmedQuery = query.trim();
  if (!trimmedQuery) {
    return null;
  }

  const compactQuery = trimmedQuery.replace(/\s+/g, '');
  if (/^\+?\d+$/.test(compactQuery)) {
    const phone = compactQuery.startsWith('+91')
      ? compactQuery.slice(3)
      : compactQuery;
    return /^\d{10}$/.test(phone) ? { type: 'phone', value: phone } : null;
  }

  return { type: 'identifier', value: trimmedQuery.toUpperCase() };
}

function searchOrders(database, query) {
  const normalizedQuery = normalizeQuery(query);
  if (!normalizedQuery) {
    return [];
  }

  let customerPhone = normalizedQuery.value;
  if (normalizedQuery.type === 'identifier') {
    const order = database
      .prepare('SELECT customer_phone FROM orders WHERE order_id = ? LIMIT 1')
      .get(normalizedQuery.value);
    const awb = order
      ? null
      : database
          .prepare('SELECT customer_phone FROM orders WHERE awb = ? LIMIT 1')
          .get(normalizedQuery.value);
    const match = order || awb;

    if (!match) {
      return [];
    }
    customerPhone = match.customer_phone;
  }

  return database
    .prepare(
      `SELECT * FROM orders
       WHERE customer_phone = ?
       ORDER BY created_at DESC, order_id DESC`,
    )
    .all(customerPhone);
}

module.exports = { searchOrders };
