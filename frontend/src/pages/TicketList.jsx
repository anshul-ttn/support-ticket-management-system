import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { downloadBlob, exportTicketsCsv, listTickets } from '../api/client';
import StatusBadge from '../components/StatusBadge';
import { useCurrentUser } from '../context/CurrentUserContext';
import { useErrorToast } from '../components/ErrorToast';
import { formatDateTime, formatPriorityLabel } from '../utils/statusTransitions';
import styles from './TicketList.module.css';

export default function TicketList() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const { currentUser } = useCurrentUser();
  const { showError, showSuccess } = useErrorToast();

  const loadTickets = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listTickets();
      setTickets(data);
    } catch (error) {
      showError(error);
    } finally {
      setLoading(false);
    }
  }, [showError]);

  useEffect(() => {
    loadTickets();
  }, [loadTickets]);

  async function handleExport() {
    if (!currentUser) {
      showError(new Error('Select a user before exporting tickets.'));
      return;
    }

    setExporting(true);
    try {
      const { blob, filename } = await exportTicketsCsv(currentUser.id);
      downloadBlob(blob, filename);
      showSuccess('Tickets exported successfully.');
    } catch (error) {
      showError(error);
    } finally {
      setExporting(false);
    }
  }

  return (
    <div className={styles.page}>
      <div className={styles.toolbar}>
        <div>
          <h1 className={styles.title}>Tickets</h1>
          <p className={styles.subtitle}>All support requests in the queue</p>
        </div>
        <div className={styles.actions}>
          <button
            type="button"
            className={styles.secondaryButton}
            onClick={handleExport}
            disabled={exporting || !currentUser}
          >
            {exporting ? 'Exporting…' : 'Export my tickets'}
          </button>
          <Link to="/tickets/new" className={styles.primaryButton}>
            New ticket
          </Link>
        </div>
      </div>

      {loading ? (
        <p className={styles.status}>Loading tickets…</p>
      ) : tickets.length === 0 ? (
        <p className={styles.status}>No tickets yet. Create the first one.</p>
      ) : (
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Title</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Assignee</th>
                <th>Created by</th>
                <th>Updated</th>
              </tr>
            </thead>
            <tbody>
              {tickets.map((ticket) => (
                <tr key={ticket.id}>
                  <td>
                    <Link to={`/tickets/${ticket.id}`} className={styles.ticketLink}>
                      {ticket.title}
                    </Link>
                  </td>
                  <td>{formatPriorityLabel(ticket.priority)}</td>
                  <td>
                    <StatusBadge status={ticket.status} />
                  </td>
                  <td>{ticket.assignedTo?.name ?? 'Unassigned'}</td>
                  <td>{ticket.createdBy?.name ?? '—'}</td>
                  <td>{formatDateTime(ticket.updatedAt)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
