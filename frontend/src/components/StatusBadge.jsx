import { formatStatusLabel } from '../utils/statusTransitions';
import styles from './StatusBadge.module.css';

const STATUS_CLASS = {
  open: styles.open,
  in_progress: styles.inProgress,
  resolved: styles.resolved,
  closed: styles.closed,
  cancelled: styles.cancelled,
};

export default function StatusBadge({ status }) {
  return (
    <span className={`${styles.badge} ${STATUS_CLASS[status] || ''}`}>
      {formatStatusLabel(status)}
    </span>
  );
}
