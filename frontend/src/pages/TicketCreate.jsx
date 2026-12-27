import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { createTicket } from '../api/client';
import { useCurrentUser } from '../context/CurrentUserContext';
import { useErrorToast } from '../components/ErrorToast';
import styles from './TicketForm.module.css';

const PRIORITIES = ['low', 'medium', 'high'];

export default function TicketCreate() {
  const navigate = useNavigate();
  const { currentUser, users } = useCurrentUser();
  const { showError, showSuccess } = useErrorToast();
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    title: '',
    description: '',
    priority: 'medium',
    assignedTo: '',
  });

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (!currentUser) {
      showError(new Error('Select a user before creating a ticket.'));
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        title: form.title.trim(),
        description: form.description.trim(),
        priority: form.priority,
        createdBy: currentUser.id,
      };

      if (form.assignedTo) {
        payload.assignedTo = Number(form.assignedTo);
      }

      await createTicket(payload);
      showSuccess('Ticket created successfully.');
      navigate('/');
    } catch (error) {
      showError(error);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className={styles.page}>
      <header className={styles.pageHeader}>
        <div>
          <Link to="/" className={styles.backLink}>
            ← All tickets
          </Link>
          <h1 className={styles.title}>New ticket</h1>
          <p className={styles.subtitle}>Submit a new support request</p>
        </div>
      </header>

      <div className={styles.card}>
        <form className={styles.form} onSubmit={handleSubmit}>
          <label className={styles.field}>
            <span className={styles.label}>Title</span>
            <input
              type="text"
              required
              maxLength={255}
              value={form.title}
              onChange={(event) => updateField('title', event.target.value)}
              placeholder="Brief summary of the issue"
            />
          </label>

          <label className={styles.field}>
            <span className={styles.label}>Description</span>
            <textarea
              rows={5}
              value={form.description}
              onChange={(event) => updateField('description', event.target.value)}
              placeholder="Steps to reproduce, context, or notes"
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
                    {priority.charAt(0).toUpperCase() + priority.slice(1)}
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

          <div className={styles.actions}>
            <button type="submit" className={styles.submit} disabled={submitting}>
              {submitting ? 'Creating…' : 'Create ticket'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}