import React, { useEffect, useMemo, useRef, useState } from 'react';

function formatDate(value) {
  if (!value) {
    return '';
  }
  return new Date(`${value.slice(0, 10)}T00:00:00Z`).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    timeZone: 'UTC',
  });
}

function formatTotal(value) {
  return `₹${Number(value).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
}

function formatStatus(value) {
  return value ? `${value[0].toUpperCase()}${value.slice(1)}` : 'Unknown';
}

function formatChannel(value) {
  return value?.toLowerCase() === 'whatsapp' ? 'WhatsApp' : formatStatus(value);
}

function getCustomerName(ticket) {
  return ticket.latestOrder?.customer_name || 'Unknown customer';
}

function App() {
  const [page, setPage] = useState('tickets');
  const [replyDrafts, setReplyDrafts] = useState({});

  function updateReply(ticketId, reply) {
    setReplyDrafts((drafts) => ({ ...drafts, [ticketId]: reply }));
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">Daily Brew Support</div>
        <nav className="main-nav" aria-label="Main navigation">
          <button
            className={page === 'tickets' ? 'nav-link active' : 'nav-link'}
            type="button"
            aria-current={page === 'tickets' ? 'page' : undefined}
            onClick={() => setPage('tickets')}
          >
            Tickets
          </button>
          <button
            className={page === 'search' ? 'nav-link active' : 'nav-link'}
            type="button"
            aria-current={page === 'search' ? 'page' : undefined}
            onClick={() => setPage('search')}
          >
            Search
          </button>
        </nav>
      </header>

      {page === 'tickets' ? (
        <TicketsPage replyDrafts={replyDrafts} updateReply={updateReply} />
      ) : (
        <SearchPage />
      )}
    </div>
  );
}

function TicketsPage({ replyDrafts, updateReply }) {
  const [tickets, setTickets] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [reload, setReload] = useState(0);
  const [orders, setOrders] = useState([]);
  const [ordersLoading, setOrdersLoading] = useState(false);
  const [ordersError, setOrdersError] = useState('');
  const [copyMessage, setCopyMessage] = useState('');

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError('');

    fetch('/api/tickets', { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Request failed (${response.status}).`);
        }
        return response.json();
      })
      .then((data) => {
        setTickets(data);
        setSelectedId((currentId) =>
          data.some((ticket) => ticket.ticket_id === currentId)
            ? currentId
            : data[0]?.ticket_id ?? null,
        );
      })
      .catch((requestError) => {
        if (requestError.name !== 'AbortError') {
          setError(requestError.message || 'Could not load tickets.');
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [reload]);

  const selectedTicket = tickets.find((ticket) => ticket.ticket_id === selectedId) ?? null;

  useEffect(() => {
    if (!selectedTicket) {
      setOrders([]);
      setOrdersError('');
      setOrdersLoading(false);
      return undefined;
    }

    const controller = new AbortController();
    setOrders([]);
    setOrdersError('');
    setOrdersLoading(true);

    fetch(`/api/search?q=${encodeURIComponent(selectedTicket.customer_phone)}`, {
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Request failed (${response.status}).`);
        }
        return response.json();
      })
      .then(setOrders)
      .catch((requestError) => {
        if (requestError.name !== 'AbortError') {
          setOrdersError(requestError.message || 'Could not load order details.');
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setOrdersLoading(false);
        }
      });

    return () => controller.abort();
  }, [selectedTicket?.customer_phone]);

  const openTicketCount = selectedTicket
    ? tickets.filter((ticket) => ticket.customer_phone === selectedTicket.customer_phone).length
    : 0;
  const draft = selectedTicket
    ? replyDrafts[selectedTicket.ticket_id] ?? selectedTicket.suggestedReply
    : '';
  const lateOrderIds = selectedTicket?.flags?.lateShippedOrderIds ?? [];
  const latestOrder = selectedTicket?.latestOrder ?? null;
  const relevantOrders = useMemo(() => {
    const latest = latestOrder
      ? orders.find((order) => order.order_id === latestOrder.order_id) ?? latestOrder
      : null;
    const lateOrders = orders.filter(
      (order) =>
        lateOrderIds.includes(order.order_id) &&
        order.order_id !== latestOrder?.order_id,
    );
    return [...(latest ? [latest] : []), ...lateOrders];
  }, [lateOrderIds, latestOrder, orders]);

  async function copyReply() {
    if (!selectedTicket) {
      return;
    }
    try {
      await navigator.clipboard.writeText(draft);
      setCopyMessage('Reply copied.');
    } catch (copyError) {
      setCopyMessage(`Could not copy reply: ${copyError.message || 'clipboard unavailable'}`);
    }
  }

  if (loading) {
    return <main className="tickets-layout"><p className="state-card" role="status">Loading tickets…</p></main>;
  }

  if (error) {
    return (
      <main className="tickets-layout">
        <div className="state-card error-state" role="alert">
          <p>Could not load tickets: {error}</p>
          <button className="secondary-button" type="button" onClick={() => setReload((count) => count + 1)}>
            Try again
          </button>
        </div>
      </main>
    );
  }

  if (tickets.length === 0) {
    return (
      <main className="tickets-layout">
        <section className="ticket-sidebar">
          <h1>Open tickets</h1>
          <p className="state-card">There are no open tickets.</p>
        </section>
      </main>
    );
  }

  return (
    <main className="tickets-layout">
      <aside className="ticket-sidebar">
        <h1>Open tickets</h1>
        <div className="ticket-list">
          {tickets.map((ticket) => (
            <button
              className={`ticket-list-item${ticket.ticket_id === selectedTicket?.ticket_id ? ' selected' : ''}`}
              key={ticket.ticket_id}
              type="button"
              aria-pressed={ticket.ticket_id === selectedTicket?.ticket_id}
              onClick={() => {
                setSelectedId(ticket.ticket_id);
                setCopyMessage('');
              }}
            >
              <span className="ticket-list-title">{ticket.ticket_id} · {getCustomerName(ticket)}</span>
              <span className="ticket-list-message">“{ticket.message}”</span>
            </button>
          ))}
        </div>
      </aside>

      {selectedTicket && (
        <section className="ticket-detail" aria-label={`Ticket ${selectedTicket.ticket_id}`}>
          <div className="ticket-heading">
            <h2>
              {getCustomerName(selectedTicket)} · {selectedTicket.customer_phone} · {formatChannel(selectedTicket.channel)}
            </h2>
            {openTicketCount > 1 && (
              <span className="open-count-flag">{openTicketCount} open tickets</span>
            )}
          </div>

          {lateOrderIds.length > 0 && (
            <div className="late-warning" role="note">
              <strong>Check before replying:</strong> an order ({lateOrderIds.join(', ')}) is still marked as shipped more than 7 days ago.
            </div>
          )}

          {ordersLoading && <p className="inline-state" role="status">Loading order details…</p>}
          {ordersError && <p className="inline-error" role="alert">Could not load order details: {ordersError}</p>}

          {!ordersLoading && !ordersError && relevantOrders.length === 0 && (
            <p className="order-card empty-order">No orders found for this ticket.</p>
          )}
          {!ordersLoading && !ordersError && relevantOrders.map((order, index) => {
            const isLatest = index === 0 && order.order_id === latestOrder?.order_id;
            const isLate = lateOrderIds.includes(order.order_id);
            return (
              <article className="order-card" key={order.order_id}>
                <strong>
                  {isLatest ? 'Latest: ' : ''}
                  {order.order_id} · {formatStatus(order.status)}
                  {isLate ? ' · Late' : ''}
                </strong>
                <span>
                  {order.items} · {formatTotal(order.total)} · {formatDate(order.created_at)}
                  {!isLatest && order.courier ? ` · ${order.courier} ${order.awb}` : ''}
                </span>
              </article>
            );
          })}

          <label className="reply-label" htmlFor="suggested-reply">
            Suggested reply (edit before sending)
          </label>
          <textarea
            id="suggested-reply"
            className="reply-editor"
            value={draft}
            onChange={(event) => updateReply(selectedTicket.ticket_id, event.target.value)}
          />
          <div className="reply-actions">
            <button className="primary-button" type="button" onClick={copyReply}>
              Copy reply
            </button>
            <span className="copy-message" role="status">{copyMessage}</span>
          </div>
        </section>
      )}
    </main>
  );
}

function SearchPage() {
  const [query, setQuery] = useState('9876500011');
  const [orders, setOrders] = useState([]);
  const [hasSearched, setHasSearched] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchDuration, setSearchDuration] = useState(null);
  const [submittedQuery, setSubmittedQuery] = useState('9876500011');
  const [searchVersion, setSearchVersion] = useState(0);
  const matchedRowRef = useRef(null);

  useEffect(() => {
    const controller = new AbortController();
    const startedAt = performance.now();
    setLoading(true);
    setError('');
    setSearchDuration(null);

    fetch(`/api/search?q=${encodeURIComponent(submittedQuery)}`, {
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Request failed (${response.status}).`);
        }
        return response.json();
      })
      .then((data) => {
        setOrders(data);
        setSearchDuration((performance.now() - startedAt) / 1000);
      })
      .catch((requestError) => {
        if (requestError.name !== 'AbortError') {
          setOrders([]);
          setSearchDuration((performance.now() - startedAt) / 1000);
          setError(requestError.message || 'Could not search orders.');
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [searchVersion, submittedQuery]);

  function search(event) {
    event.preventDefault();
    setHasSearched(true);
    setError('');

    const value = query.trim();
    if (!value) {
      setOrders([]);
      setSearchDuration(null);
      setError('Enter a phone, order ID or AWB.');
      setLoading(false);
      return;
    }

    setOrders([]);
    setSearchDuration(null);
    setSubmittedQuery(value);
    setSearchVersion((version) => version + 1);
  }

  const customerName = orders[0]?.customer_name;
  const orderSummary = useMemo(() => {
    const countStatus = (status) =>
      orders.filter((order) => order.status.toLowerCase() === status).length;

    return [
      { label: 'Total orders', count: orders.length },
      { label: 'Delivered', count: countStatus('delivered') },
      { label: 'Returned', count: countStatus('returned') },
      { label: 'Processing', count: countStatus('processing') },
      { label: 'Packed', count: countStatus('packed') },
      {
        label: 'Shipped',
        count: orders.filter((order) => order.status === 'shipped' && !order.isLate).length,
      },
      {
        label: 'Shipped · Late',
        count: orders.filter((order) => order.status === 'shipped' && order.isLate).length,
        late: true,
      },
      { label: 'Cancelled', count: countStatus('cancelled') },
    ];
  }, [orders]);
  const normalizedQuery = submittedQuery.trim().toUpperCase();
  const matchedOrder = orders.find(
    (order) =>
      order.order_id.toUpperCase() === normalizedQuery ||
      order.awb.toUpperCase() === normalizedQuery,
  );

  useEffect(() => {
    matchedRowRef.current?.scrollIntoView({ block: 'nearest' });
  }, [matchedOrder?.order_id]);

  return (
    <main className="search-page">
      <form className="search-form" onSubmit={search}>
        <label htmlFor="order-search">Phone, order ID or AWB</label>
        <div className="search-controls">
          <input
            id="order-search"
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Enter phone, order ID or AWB"
          />
          <button className="primary-button search-button" type="submit" disabled={loading}>
            {loading ? 'Searching…' : 'Search'}
          </button>
        </div>
      </form>

      {loading && <p className="state-card search-state" role="status">Searching orders…</p>}
      {!loading && error && <p className="state-card error-state search-state" role="alert">{error}</p>}
      {!loading && !error && hasSearched && orders.length === 0 && (
        <div className="search-empty">
          {searchDuration !== null && (
            <p className="search-duration" role="status">
              Search completed in {searchDuration.toFixed(3)} seconds.
            </p>
          )}
          <p className="state-card search-state">No orders found.</p>
        </div>
      )}
      {!loading && !error && orders.length > 0 && (
        <section className="search-results">
          <div className="search-results-heading">
            <h1>{customerName} · {orders.length} {orders.length === 1 ? 'order' : 'orders'}, newest first</h1>
            {searchDuration !== null && (
              <p className="search-duration" role="status">
                Found in {searchDuration.toFixed(3)} seconds
              </p>
            )}
          </div>
          <div className="order-summary" aria-label="Order status totals">
            {orderSummary.map((summary) => (
              <div
                className={`summary-card${summary.late ? ' late-summary' : ''}`}
                key={summary.label}
              >
                <span>{summary.label}</span>
                <strong>{summary.count}</strong>
              </div>
            ))}
          </div>
          <div className="table-scroll">
            <table className="orders-table">
              <thead>
                <tr>
                  <th>Order</th>
                  <th>Date</th>
                  <th>Items</th>
                  <th>Status</th>
                  <th>Courier / AWB</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                {orders.map((order) => {
                  const isMatch = order.order_id === matchedOrder?.order_id;
                  const rowClass = [
                    order.isLate && 'late-row',
                    isMatch && 'matched-row',
                  ].filter(Boolean).join(' ');

                  return (
                    <tr
                      className={rowClass}
                      key={order.order_id}
                      ref={isMatch ? matchedRowRef : null}
                    >
                      <td>
                        {order.order_id}
                        {isMatch && (
                          <span className="match-badge">Match · {order.customer_name}</span>
                        )}
                      </td>
                      <td>{formatDate(order.created_at)}</td>
                      <td>{order.items}</td>
                      <td className={order.isLate ? 'late-status' : ''}>
                        {formatStatus(order.status)}{order.isLate ? ' · Late' : ''}
                      </td>
                      <td>{order.courier && order.awb ? `${order.courier} ${order.awb}` : 'Not assigned'}</td>
                      <td>{formatTotal(order.total)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </main>
  );
}

export default App;
