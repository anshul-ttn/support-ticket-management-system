import { Link, Outlet } from 'react-router-dom';
import UserSwitcher from './UserSwitcher';
import styles from './Layout.module.css';

export default function Layout() {
  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={styles.brand}>
          <Link to="/" className={styles.brandLink}>
            <span className={styles.brandMark}>TD</span>
            <span className={styles.brandName}>Ticket Desk</span>
          </Link>
        </div>
        <UserSwitcher />
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
