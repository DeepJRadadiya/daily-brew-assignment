const { getReferenceDate, isLateShippedOrder } = require('./flags');

function replyForOrder(order) {
  if (!order) {
    return "I couldn't find an order linked to this ticket. Could you share your order ID?";
  }

  switch (order.status) {
    case 'processing':
      return 'Your order is being processed. Our team will check its status.';
    case 'packed':
      return 'Your order has not shipped yet.';
    case 'shipped':
      return `Your order has shipped. Courier: ${order.courier || 'not listed'}; AWB: ${order.awb || 'not listed'}.`;
    case 'delivered':
      return 'The order shows as delivered. Could you please confirm you received it?';
    case 'returned':
      return 'The order shows as returned. Our team will check what happened.';
    case 'cancelled':
      return 'The order shows as cancelled. Our team can review this further.';
    default:
      return 'I could not confirm the latest order status. Our support team will review it.';
  }
}

function createSuggestedReply(latestOrder, customerOrders, referenceDate = getReferenceDate()) {
  const reply = replyForOrder(latestOrder);
  if (!latestOrder) {
    return reply;
  }

  const otherLateOrders = customerOrders.filter(
    (order) =>
      order.order_id !== latestOrder.order_id &&
      isLateShippedOrder(order, referenceDate),
  );
  if (otherLateOrders.length === 0) {
    return reply;
  }

  const orderIds = otherLateOrders.map((order) => order.order_id);
  const subject =
    orderIds.length === 1
      ? `order ${orderIds[0]} is`
      : `orders ${orderIds.join(', ')} are`;
  return `${reply} I also see ${subject} still marked as shipped more than 7 days ago.`;
}

module.exports = { createSuggestedReply };
