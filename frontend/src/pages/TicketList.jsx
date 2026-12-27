import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { downloadBlob, exportTicketsCsv, listTickets } from '../api/client';
import StatusBadge from '../components/StatusBadge';
import { IconTicketEmpty } from '../components/AppIcon';
import { useCurrentUser } from '../context/CurrentUserContext';
import { useErrorToast } from '../components/ErrorToast';
import { formatDateTime, formatPriorityLabel } from '../utils/statusTransitions';
import styles from './TicketList.module.css';

function countByStatus(tickets, status) {
  return tickets.filter((t) => t.status === status).length;
}

export default function TicketList() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const { currentUser, loading: usersLoading } = useCurrentUser();
  const { showError, showSuccess } = useErrorToast();

  const stats = useMemo(
    () => ({
      total: tickets.length,
      open: countByStatus(tickets, 'open'),
      inProgress: countByStatus(tickets, 'in_progress'),
      resolved: countByStatus(tickets, 'resolved'),
    }),
    [tickets],
  );

  const loadTickets = useCallback(async () => {
    if (!currentUser) {
      return;
    }
    setLoading(true);
    try {
      const data = await listTickets();
      setTickets(data);
    } catch (error) {
      showError(error);
    } finally {
      setLoading(false);
    }
  }, [showError, currentUser]);

  useEffect(() => {
    if (usersLoading || !currentUser) {
      setLoading(usersLoading);
      return;
    }
    loadTickets();
  }, [loadTickets, currentUser, usersLoading]);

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
      <header className={styles.pageHeader}>
        <div>
          <h1 className={styles.title}>Tickets</h1>
          <p className={styles.subtitle}>Manage and track support requests</p>
        </div>
        <div className={styles.actions}>
          <button
            type="button"
            className={styles.secondaryButton}
            onClick={handleExport}
            disabled={exporting || !currentUser}
          >
            {exporting ? 'Exporting…' : 'Export CSV'}
          </button>
          <Link to="/tickets/new" className={styles.primaryButton}>
            New ticket
          </Link>
        </div>
      </header>

      <div className={styles.stats}>
        <div className={styles.statCard}>
          <span className={styles.statLabel}>Total</span>
          <span className={styles.statValue}>{loading ? '—' : stats.total}</span>
        </div>
        <div className={styles.statCard}>
          <span className={styles.statLabel}>Open</span>
          <span className={`${styles.statValue} ${styles.statOpen}`}>
            {loading ? '—' : stats.open}
          </span>
        </div>
        <div className={styles.statCard}>
          <span className={styles.statLabel}>In progress</span>
          <span className={`${styles.statValue} ${styles.statProgress}`}>
            {loading ? '—' : stats.inProgress}
          </span>
        </div>
        <div className={styles.statCard}>
          <span className={styles.statLabel}>Resolved</span>
          <span className={`${styles.statValue} ${styles.statResolved}`}>
            {loading ? '—' : stats.resolved}
          </span>
        </div>
      </div>

      {loading ? (
        <div className={styles.tableCard}>
          <div className={styles.skeletonToolbar} />
          {[1, 2, 3, 4, 5].map((n) => (
            <div key={n} className={styles.skeletonRow} />
          ))}
        </div>
      ) : tickets.length === 0 ? (
        <div className={styles.empty}>
          <IconTicketEmpty className={styles.emptyIcon} />
          <h2 className={styles.emptyTitle}>No tickets yet</h2>
          <p className={styles.emptyText}>
            Create your first support request to get started.
          </p>
          <Link to="/tickets/new" className={styles.primaryButton}>
            Create ticket
          </Link>
        </div>
      ) : (
        <div className={styles.tableCard}>
          <div className={styles.tableWrap}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th>ID</th>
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
                    <td className={styles.idCell}>#{ticket.id}</td>
                    <td>
                      <Link
                        to={`/tickets/${ticket.id}`}
                        className={styles.ticketLink}
                      >
                        {ticket.title}
                      </Link>
                    </td>
                    <td>{formatPriorityLabel(ticket.priority)}</td>
                    <td>
                      <StatusBadge status={ticket.status} />
                    </td>
                    <td>{ticket.assignedTo?.name ?? 'Unassigned'}</td>
                    <td>{ticket.createdBy?.name ?? '—'}</td>
                    <td className={styles.dateCell}>
                      {formatDateTime(ticket.updatedAt)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}