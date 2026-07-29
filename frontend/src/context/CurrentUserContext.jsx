import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { listUsers } from '../api/client';

const STORAGE_KEY = 'c1-current-user-id';

const CurrentUserContext = createContext(null);

export function CurrentUserProvider({ children }) {
  const [users, setUsers] = useState([]);
  const [currentUserId, setCurrentUserIdState] = useState(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? Number(stored) : null;
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function loadUsers() {
      try {
        const data = await listUsers();
        if (!cancelled) {
          setUsers(data);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadUsers();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!users.length) {
      return;
    }
    const exists = users.some((user) => user.id === currentUserId);
    if (!exists) {
      setCurrentUserIdState(users[0].id);
      localStorage.setItem(STORAGE_KEY, String(users[0].id));
    }
  }, [users, currentUserId]);

  const setCurrentUserId = useCallback((id) => {
    setCurrentUserIdState(id);
    localStorage.setItem(STORAGE_KEY, String(id));
  }, []);

  const currentUser = useMemo(
    () => users.find((user) => user.id === currentUserId) ?? null,
    [users, currentUserId],
  );

  const value = useMemo(
    () => ({
      users,
      currentUser,
      currentUserId,
      setCurrentUserId,
      loading,
      error,
    }),
    [users, currentUser, currentUserId, setCurrentUserId, loading, error],
  );

  return (
    <CurrentUserContext.Provider value={value}>
      {children}
    </CurrentUserContext.Provider>
  );
}

export function useCurrentUser() {
  const context = useContext(CurrentUserContext);
  if (!context) {
    throw new Error('useCurrentUser must be used within CurrentUserProvider');
  }
  return context;
}
