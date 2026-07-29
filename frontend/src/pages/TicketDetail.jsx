import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  addComment,
  changeStatus,
  getTicket,
  listComments,
  updateTicket,
} from '../api/client';
import StatusBadge from '../components/StatusBadge';
import { useCurrentUser } from '../context/CurrentUserContext';
import { useErrorToast } from '../components/ErrorToast';
import {
  formatDateTime,
  formatPriorityLabel,
  formatStatusLabel,
  getAllowedStatusTransitions,
} from '../utils/statusTransitions';
import styles from './TicketDetail.module.css';

const PRIORITIES = ['low', 'medium', 'high'];

export default function TicketDetail() {
  const { id } = useParams();
  const { currentUser, users } = useCurrentUser();
  const { showError, showSuccess } = useErrorToast();

  const [ticket, setTicket] = useState(null);
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [commentText, setCommentText] = useState('');
  const [commentSubmitting, setCommentSubmitting] = useState(false);

  const [form, setForm] = useState({
    title: '',
    description: '',
    priority: 'medium',
    assignedTo: '',
    status: 'open',
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [ticketData, commentsData] = await Promise.all([
        getTicket(id),
        listComments(id),
      ]);
      setTicket(ticketData);
      setComments(commentsData);
      setForm({
        title: ticketData.title,
        description: ticketData.description || '',
        priority: ticketData.priority,
        assignedTo: ticketData.assignedTo?.id?.toString() || '',
        status: ticketData.status,
      });
    } catch (error) {
      showError(error);
    } finally {
      setLoading(false);
    }
  }, [id, showError]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSave(event) {
    event.preventDefault();
    setSaving(true);
    try {
      const payload = {
        title: form.title.trim(),
        description: form.description.trim(),
        priority: form.priority,
        assignedTo: form.assignedTo ? Number(form.assignedTo) : null,
      };
      let updated = await updateTicket(id, payload);

      if (form.status !== ticket.status) {
        updated = await changeStatus(id, form.status);
      }

      setTicket(updated);
      setForm((prev) => ({
        ...prev,
        title: updated.title,
        description: updated.description || '',
        priority: updated.priority,
        assignedTo: updated.assignedTo?.id?.toString() || '',
        status: updated.status,
      }));
      showSuccess('Ticket updated successfully.');
    } catch (error) {
      showError(error);
    } finally {
      setSaving(false);
    }
  }

  async function handleAddComment(event) {
    event.preventDefault();

    if (!currentUser) {
      showError(new Error('Select a user before adding a comment.'));
      return;
    }

    const message = commentText.trim();
    if (!message) {
      return;
    }

    setCommentSubmitting(true);
    try {
      const comment = await addComment(id, {
        message,
        createdBy: currentUser.id,
      });
      setComments((prev) => [...prev, comment]);
      setCommentText('');
      showSuccess('Comment added successfully.');
    } catch (error) {
      showError(error);
    } finally {
      setCommentSubmitting(false);
    }
  }

  if (loading) {
    return <p className={styles.status}>Loading ticket…</p>;
  }

  if (!ticket) {
    return (
      <div>
        <p className={styles.status}>Ticket not found.</p>
        <Link to="/">← Back to list</Link>
      </div>
    );
  }

  const allowedTransitions = getAllowedStatusTransitions(ticket.status);
  const statusOptions = [ticket.status, ...allowedTransitions.filter((s) => s !== ticket.status)];

  return (
    <div className={styles.page}>
      <div className={styles.header}>
        <div>
          <Link to="/" className={styles.backLink}>
            ← All tickets
          </Link>
          <h1 className={styles.title}>{ticket.title}</h1>
          <div className={styles.meta}>
            <StatusBadge status={ticket.status} />
            <span>#{ticket.id}</span>
            <span>Created {formatDateTime(ticket.createdAt)}</span>
            <span>by {ticket.createdBy?.name}</span>
          </div>
        </div>
      </div>

      <div className={styles.grid}>
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Details</h2>
          <form className={styles.form} onSubmit={handleSave}>
            <label className={styles.field}>
              <span className={styles.label}>Title</span>
              <input
                type="text"
                required
                value={form.title}
                onChange={(event) => updateField('title', event.target.value)}
              />
            </label>

            <label className={styles.field}>
              <span className={styles.label}>Description</span>
              <textarea
                rows={5}
                value={form.description}
                onChange={(event) => updateField('description', event.target.value)}
              />
            </label>

            <div className={styles.row}>
              <label className={styles.field}>
                <span className={styles.label}>Priority</span>
                <select
                  value={form.priority}
                  onChange={(event) => updateField('priority', event.target.value)}
                >
                  {PRIORITIES.map((priority) => (
                    <option key={priority} value={priority}>
                      {formatPriorityLabel(priority)}
                    </option>
                  ))}
                </select>
              </label>

              <label className={styles.field}>
                <span className={styles.label}>Assign to</span>
                <select
                  value={form.assignedTo}
                  onChange={(event) => updateField('assignedTo', event.target.value)}
                >
                  <option value="">Unassigned</option>
                  {users.map((user) => (
                    <option key={user.id} value={user.id}>
                      {user.name}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <label className={styles.field}>
              <span className={styles.label}>Status</span>
              {allowedTransitions.length > 0 ? (
                <select
                  value={form.status}
                  onChange={(event) => updateField('status', event.target.value)}
                >
                  {statusOptions.map((status) => (
                    <option key={status} value={status}>
                      {formatStatusLabel(status)}
                    </option>
                  ))}
                </select>
              ) : (
                <p className={styles.terminalNote}>
                  {formatStatusLabel(ticket.status)} — terminal state, cannot change.
                </p>
              )}
            </label>

            <button type="submit" className={styles.saveButton} disabled={saving}>
              {saving ? 'Saving…' : 'Save changes'}
            </button>
          </form>
        </section>

        <aside className={styles.aside}>
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Comments</h2>
            {comments.length === 0 ? (
              <p className={styles.emptyComments}>No comments yet.</p>
            ) : (
              <ul className={styles.commentList}>
                {comments.map((comment) => (
                  <li key={comment.id} className={styles.comment}>
                    <div className={styles.commentMeta}>
                      <strong>{comment.createdBy?.name}</strong>
                      <span>{formatDateTime(comment.createdAt)}</span>
                    </div>
                    <p>{comment.message}</p>
                  </li>
                ))}
              </ul>
            )}

            <form className={styles.commentForm} onSubmit={handleAddComment}>
              <label className={styles.field}>
                <span className={styles.label}>Add comment</span>
                <textarea
                  rows={3}
                  value={commentText}
                  onChange={(event) => setCommentText(event.target.value)}
                  placeholder="Write an update…"
                />
              </label>
              <button
                type="submit"
                className={styles.saveButton}
                disabled={commentSubmitting || !commentText.trim()}
              >
                {commentSubmitting ? 'Posting…' : 'Post comment'}
              </button>
            </form>
          </section>
        </aside>
      </div>
    </div>
  );
}
