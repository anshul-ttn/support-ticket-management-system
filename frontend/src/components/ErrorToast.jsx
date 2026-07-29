import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { formatApiError } from '../utils/parseApiError';
import styles from './ErrorToast.module.css';

const ErrorToastContext = createContext(null);

export function ErrorToastProvider({ children }) {
  const [toast, setToast] = useState(null);

  const showError = useCallback((error) => {
    const { message, fieldLines } = formatApiError(error);
    setToast({ type: 'error', message, fieldLines, id: Date.now() });
  }, []);

  const showSuccess = useCallback((message) => {
    setToast({ type: 'success', message, fieldLines: [], id: Date.now() });
  }, []);

  const dismiss = useCallback(() => {
    setToast(null);
  }, []);

  const value = useMemo(
    () => ({ showError, showSuccess, dismiss }),
    [showError, showSuccess, dismiss],
  );

  return (
    <ErrorToastContext.Provider value={value}>
      {children}
      {toast && (
        <Toast
          key={toast.id}
          type={toast.type}
          message={toast.message}
          fieldLines={toast.fieldLines}
          onDismiss={dismiss}
        />
      )}
    </ErrorToastContext.Provider>
  );
}

export function useErrorToast() {
  const context = useContext(ErrorToastContext);
  if (!context) {
    throw new Error('useErrorToast must be used within ErrorToastProvider');
  }
  return context;
}

function Toast({ type, message, fieldLines, onDismiss }) {
  useEffect(() => {
    const timer = setTimeout(onDismiss, 5000);
    return () => clearTimeout(timer);
  }, [onDismiss]);

  const isSuccess = type === 'success';

  return (
    <div
      className={`${styles.toast} ${isSuccess ? styles.success : styles.error}`}
      role={isSuccess ? 'status' : 'alert'}
      aria-live={isSuccess ? 'polite' : 'assertive'}
    >
      <div className={styles.content}>
        <p className={styles.message}>{message}</p>
        {fieldLines.length > 0 && (
          <ul className={styles.fieldList}>
            {fieldLines.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        )}
      </div>
      <button type="button" className={styles.dismiss} onClick={onDismiss} aria-label="Dismiss">
        ×
      </button>
    </div>
  );
}
