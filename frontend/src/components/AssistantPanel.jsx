import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ASSISTANT_NAME,
  ASSISTANT_TAGLINE,
  PRODUCT_NAME,
} from '../config/branding';
import { useCurrentUser } from '../context/CurrentUserContext';
import { postAssistantChat } from '../api/client';
import { IconChat, IconClose, IconRefresh } from './AppIcon';
import styles from './AssistantPanel.module.css';

const SUGGESTIONS = [
  "What's our SLA for high priority tickets?",
  'Summarize my open tickets',
  'How do I escalate a ticket?',
];

function formatTime(date) {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export default function AssistantPanel() {
  const { currentUser } = useCurrentUser();
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, open, loading]);

  const sendMessage = useCallback(
    async (text) => {
      const trimmed = text.trim();
      if (!trimmed || !currentUser || loading) return;
      setInput('');
      setError(null);
      const at = new Date();
      setMessages((prev) => [
        ...prev,
        { role: 'user', content: trimmed, at },
      ]);
      setLoading(true);
      try {
        const data = await postAssistantChat({
          query: trimmed,
          actorUserId: currentUser.id,
          sessionId: sessionId ?? undefined,
        });
        if (data.contextUsed?.sessionId) {
          setSessionId(data.contextUsed.sessionId);
        }
        setMessages((prev) => [
          ...prev,
          {
            role: 'assistant',
            content: data.reply,
            at: new Date(),
          },
        ]);
      } catch (err) {
        setError(err.message || 'Chat failed.');
      } finally {
        setLoading(false);
      }
    },
    [currentUser, loading, sessionId],
  );

  const send = useCallback(() => {
    sendMessage(input);
  }, [input, sendMessage]);

  const newConversation = () => {
    setSessionId(null);
    setMessages([]);
    setError(null);
  };

  function handleSuggestion(suggestion) {
    setInput(suggestion);
    sendMessage(suggestion);
  }

  if (!currentUser) {
    return null;
  }

  const fabLabel = open ? 'Minimize chat' : `Chat with ${ASSISTANT_NAME}`;

  return (
    <div className={styles.wrap}>
      {open && (
        <div className={styles.panel} role="dialog" aria-label={`${ASSISTANT_NAME} chat`}>
          <header className={styles.panelHeader}>
            <div className={styles.headerIdentity}>
              <span className={styles.botAvatar} aria-hidden>
                A
              </span>
              <div>
                <span className={styles.botName}>{ASSISTANT_NAME}</span>
                <span className={styles.botStatus}>
                  <span className={styles.onlineDot} aria-hidden />
                  Online · {PRODUCT_NAME}
                </span>
              </div>
            </div>
            <div className={styles.headerActions}>
              <button
                type="button"
                className={styles.iconBtn}
                onClick={newConversation}
                title="New conversation"
                aria-label="New conversation"
              >
                <IconRefresh />
              </button>
              <button
                type="button"
                className={styles.iconBtn}
                onClick={() => setOpen(false)}
                title="Minimize"
                aria-label="Minimize chat"
              >
                <IconClose />
              </button>
            </div>
          </header>

          <div className={styles.messages}>
            {messages.length === 0 && !loading && (
              <div className={styles.welcome}>
                <p className={styles.welcomeTitle}>
                  Hi, I&apos;m {ASSISTANT_NAME}
                </p>
                <p className={styles.welcomeText}>{ASSISTANT_TAGLINE}</p>
                <p className={styles.suggestLabel}>Try asking:</p>
                <div className={styles.chips}>
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      type="button"
                      className={styles.chip}
                      onClick={() => handleSuggestion(s)}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m, i) => (
              <div
                key={`${m.role}-${i}-${m.at?.getTime?.() ?? i}`}
                className={
                  m.role === 'user' ? styles.msgRowUser : styles.msgRowBot
                }
              >
                <div className={styles.msgMeta}>
                  <span>{m.role === 'user' ? 'You' : ASSISTANT_NAME}</span>
                  {m.at && <span>{formatTime(m.at)}</span>}
                </div>
                <div
                  className={
                    m.role === 'user' ? styles.userMsg : styles.assistantMsg
                  }
                >
                  {m.content}
                </div>
              </div>
            ))}

            {loading && (
              <div className={styles.msgRowBot}>
                <div className={styles.msgMeta}>
                  <span>{ASSISTANT_NAME}</span>
                </div>
                <div className={styles.typing} aria-live="polite" aria-busy="true">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {error && (
            <div className={styles.errorBanner} role="alert">
              {error}
            </div>
          )}

          <form
            className={styles.form}
            onSubmit={(e) => {
              e.preventDefault();
              send();
            }}
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={`Message ${ASSISTANT_NAME}…`}
              disabled={loading}
              aria-label="Message"
            />
            <button
              type="submit"
              className={styles.sendBtn}
              disabled={loading || !input.trim()}
            >
              Send
            </button>
          </form>
        </div>
      )}

      <div className={styles.fabWrap}>
        <span className={styles.fabHint} aria-hidden>
          Chat with {ASSISTANT_NAME}
        </span>
        <button
          type="button"
          className={styles.fab}
          onClick={() => setOpen((v) => !v)}
          aria-expanded={open}
          aria-label={fabLabel}
        >
          {open ? <IconClose width={22} height={22} /> : <IconChat />}
        </button>
      </div>
    </div>
  );
}