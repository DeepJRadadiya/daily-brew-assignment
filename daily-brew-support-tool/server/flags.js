const DAY_MS = 24 * 60 * 60 * 1000;
const LATE_SHIPMENT_DAYS = 7;

function parseCalendarDate(value, label) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    throw new TypeError(`${label} must use YYYY-MM-DD format.`);
  }

  const date = new Date(`${value}T00:00:00.000Z`);
  if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== value) {
    throw new RangeError(`${label} is not a valid calendar date.`);
  }

  return date;
}

function getReferenceDate(referenceDate) {
  const configuredDate = referenceDate ?? process.env.REFERENCE_DATE;
  const date = configuredDate || new Date().toISOString().slice(0, 10);
  parseCalendarDate(date, 'REFERENCE_DATE');
  return date;
}

function isLateShippedOrder(order, referenceDate = getReferenceDate()) {
  if (!order || order.status !== 'shipped' || !order.shipped_at) {
    return false;
  }

  const reference = parseCalendarDate(referenceDate, 'REFERENCE_DATE');
  const shipped = parseCalendarDate(order.shipped_at.slice(0, 10), 'shipped_at');
  const ageInDays = (reference.getTime() - shipped.getTime()) / DAY_MS;
  return ageInDays > LATE_SHIPMENT_DAYS;
}

function getFlags(orders, openTicketCount, referenceDate = getReferenceDate()) {
  return {
    lateShippedOrderIds: orders
      .filter((order) => isLateShippedOrder(order, referenceDate))
      .map((order) => order.order_id),
    multipleOpenTickets: openTicketCount > 1,
  };
}

module.exports = { getFlags, getReferenceDate, isLateShippedOrder };
