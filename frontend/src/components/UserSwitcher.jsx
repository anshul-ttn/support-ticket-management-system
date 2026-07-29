import { useCurrentUser } from '../context/CurrentUserContext';
import styles from './UserSwitcher.module.css';

export default function UserSwitcher() {
  const { users, currentUserId, setCurrentUserId, loading } = useCurrentUser();

  if (loading) {
    return <span className={styles.label}>Loading users…</span>;
  }

  if (!users.length) {
    return <span className={styles.label}>No users available</span>;
  }

  return (
    <label className={styles.switcher}>
      <span className={styles.label}>Acting as</span>
      <select
        className={styles.select}
        value={currentUserId ?? ''}
        onChange={(event) => setCurrentUserId(Number(event.target.value))}
      >
        {users.map((user) => (
          <option key={user.id} value={user.id}>
            {user.name} ({user.role})
          </option>
        ))}
      </select>
    </label>
  );
}
