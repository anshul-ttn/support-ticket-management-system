import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { listUsers, setApiActorUserId } from '../api/client';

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
      const defaultId = users[0].id;
      setCurrentUserIdState(defaultId);
      localStorage.setItem(STORAGE_KEY, String(defaultId));
      setApiActorUserId(defaultId);
    }
  }, [users, currentUserId]);

  const setCurrentUserId = useCallback((id) => {
    setCurrentUserIdState(id);
    localStorage.setItem(STORAGE_KEY, String(id));
    setApiActorUserId(id);
  }, []);

  const currentUser = useMemo(
    () => users.find((user) => user.id === currentUserId) ?? null,
    [users, currentUserId],
  );

  // Sync before child useEffects run (parent effects run after children).
  const syncedActorIdRef = useRef(null);
  const actorId = currentUser?.id ?? null;
  if (syncedActorIdRef.current !== actorId) {
    syncedActorIdRef.current = actorId;
    setApiActorUserId(actorId);
  }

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
