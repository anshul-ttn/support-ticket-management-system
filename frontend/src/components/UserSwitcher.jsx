import { useCurrentUser } from '../context/CurrentUserContext';
import { initialsFromName } from '../utils/initials';
import { IconChevronDown } from './AppIcon';
import styles from './UserSwitcher.module.css';

function roleLabel(role) {
  if (!role) {
    return 'User';
  }
  return role.charAt(0).toUpperCase() + role.slice(1);
}

export default function UserSwitcher() {
  const { users, currentUser, currentUserId, setCurrentUserId, loading } =
    useCurrentUser();

  if (loading) {
    return (
      <div className={styles.card}>
        <span className={styles.muted}>Loading workspace…</span>
      </div>
    );
  }

  if (!users.length) {
    return (
      <div className={styles.card}>
        <span className={styles.muted}>No users available</span>
      </div>
    );
  }

  const displayName = currentUser?.name ?? 'Select user';
  const initials = initialsFromName(displayName);

  return (
    <div className={styles.card}>
      <div className={styles.profile}>
        <span className={styles.avatar} aria-hidden>
          {initials}
        </span>
        <div className={styles.profileText}>
          <span className={styles.name}>{displayName}</span>
          {currentUser?.role && (
            <span className={styles.role}>{roleLabel(currentUser.role)}</span>
          )}
        </div>
      </div>
      <label className={styles.selectWrap}>
        <span className={styles.srOnly}>Switch acting user</span>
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
        <IconChevronDown className={styles.selectIcon} />
      </label>
      <p className={styles.hint}>Demo: switch role to test permissions</p>
    </div>
  );
}