import { useState } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';
import { PRODUCT_NAME } from '../config/branding';
import { IconMenu, IconPlus, IconTickets } from './AppIcon';
import UserSwitcher from './UserSwitcher';
import AssistantPanel from './AssistantPanel';
import styles from './Layout.module.css';

const navLinkClass = ({ isActive }) =>
  isActive ? `${styles.navItem} ${styles.navItemActive}` : styles.navItem;

export default function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  function closeSidebar() {
    setSidebarOpen(false);
  }

  return (
    <div className={styles.shell}>
      {sidebarOpen && (
        <button
          type="button"
          className={styles.backdrop}
          aria-label="Close menu"
          onClick={closeSidebar}
        />
      )}

      <aside
        className={`${styles.sidebar} ${sidebarOpen ? styles.sidebarOpen : ''}`}
        aria-label="Main navigation"
      >
        <div className={styles.sidebarTop}>
          <Link to="/" className={styles.brand} onClick={closeSidebar}>
            <span className={styles.brandMark}>TD</span>
            <span className={styles.brandName}>{PRODUCT_NAME}</span>
          </Link>

          <nav className={styles.nav}>
            <NavLink to="/" end className={navLinkClass} onClick={closeSidebar}>
              <IconTickets className={styles.navIcon} />
              <span>All tickets</span>
            </NavLink>
            <NavLink
              to="/tickets/new"
              className={navLinkClass}
              onClick={closeSidebar}
            >
              <IconPlus className={styles.navIcon} />
              <span>New ticket</span>
            </NavLink>
          </nav>
        </div>

        <div className={styles.sidebarFooter}>
          <UserSwitcher />
        </div>
      </aside>

      <div className={styles.mainColumn}>
        <header className={styles.mobileBar}>
          <button
            type="button"
            className={styles.menuButton}
            aria-expanded={sidebarOpen}
            aria-label="Open menu"
            onClick={() => setSidebarOpen(true)}
          >
            <IconMenu />
          </button>
          <span className={styles.mobileTitle}>{PRODUCT_NAME}</span>
        </header>

        <main className={styles.main}>
          <Outlet />
        </main>
      </div>

      <AssistantPanel />
    </div>
  );
}