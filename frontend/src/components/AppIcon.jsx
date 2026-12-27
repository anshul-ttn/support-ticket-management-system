const defaults = {
  width: 20,
  height: 20,
  className: undefined,
};

export function IconTickets({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 20}
      height={height ?? 20}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M15 5H5a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9l-6-4z" />
      <path d="M15 5v4h4" />
      <path d="M8 13h8" />
      <path d="M8 17h5" />
    </svg>
  );
}

export function IconPlus({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 20}
      height={height ?? 20}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </svg>
  );
}

export function IconMenu({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 20}
      height={height ?? 20}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M4 6h16" />
      <path d="M4 12h16" />
      <path d="M4 18h16" />
    </svg>
  );
}

export function IconChat({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 24}
      height={height ?? 24}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
    </svg>
  );
}

export function IconClose({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 20}
      height={height ?? 20}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M18 6 6 18" />
      <path d="m6 6 12 12" />
    </svg>
  );
}

export function IconRefresh({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 18}
      height={height ?? 18}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
      <path d="M21 3v5h-5" />
      <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
      <path d="M8 16H3v5" />
    </svg>
  );
}

export function IconChevronDown({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 16}
      height={height ?? 16}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="m6 9 6 6 6-6" />
    </svg>
  );
}

export function IconTicketEmpty({ width, height, className } = defaults) {
  return (
    <svg
      width={width ?? 48}
      height={height ?? 48}
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M15 5H5a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9l-6-4z" />
      <path d="M15 5v4h4" />
      <path d="M12 11v4" />
      <path d="M10 13h4" />
    </svg>
  );
}