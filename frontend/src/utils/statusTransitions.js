export const TICKET_STATUSES = [
  'open',
  'in_progress',
  'resolved',
  'closed',
  'cancelled',
];

export const ALLOWED_STATUS_TRANSITIONS = {
  open: ['in_progress', 'cancelled'],
  in_progress: ['resolved', 'cancelled'],
  resolved: ['closed'],
  closed: [],
  cancelled: [],
};

export function getAllowedStatusTransitions(currentStatus) {
  return ALLOWED_STATUS_TRANSITIONS[currentStatus] ?? [];
}

export function formatStatusLabel(status) {
  return status.replace(/_/g, ' ');
}

export function formatPriorityLabel(priority) {
  return priority.charAt(0).toUpperCase() + priority.slice(1);
}

export function formatDateTime(isoString) {
  if (!isoString) {
    return '—';
  }
  return new Date(isoString).toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}
