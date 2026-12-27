import { ApiError, parseApiError } from '../utils/parseApiError';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const ACTOR_HEADER = 'X-Actor-User-Id';

let actorUserId = null;

/** Set the demo user id sent as X-Actor-User-Id on ticket API calls. */
export function setApiActorUserId(id) {
  actorUserId = id ?? null;
}

function buildUrl(path) {
  return `${API_BASE_URL.replace(/\/$/, '')}${path}`;
}

function needsActorHeader(path) {
  return path.startsWith('/api/ticket/tickets');
}

async function parseJsonResponse(response) {
  const text = await response.text();
  if (!text) {
    return null;
  }
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

async function request(path, options = {}) {
  const { method = 'GET', body, headers = {} } = options;

  const fetchOptions = {
    method,
    headers: {
      Accept: 'application/json',
      ...headers,
    },
  };

  if (needsActorHeader(path)) {
    if (actorUserId == null) {
      throw new ApiError(
        'No demo user selected. Wait for users to load or pick a user in the switcher.',
        { detail: 'Missing X-Actor-User-Id header.' },
        400,
      );
    }
    fetchOptions.headers[ACTOR_HEADER] = String(actorUserId);
  }

  if (body !== undefined) {
    fetchOptions.headers['Content-Type'] = 'application/json';
    fetchOptions.body = JSON.stringify(body);
  }

  const response = await fetch(buildUrl(path), fetchOptions);
  const json = await parseJsonResponse(response);

  if (!response.ok) {
    const { message, fieldLines } = parseApiError(
      json,
      `Request failed (${response.status}).`,
    );
    const errors = json?.errors ?? null;
    const errorMessage =
      fieldLines.length > 0 && message === 'Validation failed.'
        ? message
        : message;
    throw new ApiError(errorMessage, errors, response.status);
  }

  if (json && json.success === false) {
    const { message } = parseApiError(json);
    throw new ApiError(message, json.errors, response.status);
  }

  return json?.data ?? json;
}

export async function listUsers() {
  return request('/api/ticket/users/');
}

export async function listTickets() {
  return request('/api/ticket/tickets/');
}

export async function getTicket(id) {
  return request(`/api/ticket/tickets/${id}/`);
}

export async function createTicket(payload) {
  return request('/api/ticket/tickets/', {
    method: 'POST',
    body: { userConfirmed: true, ...payload },
  });
}

export async function updateTicket(id, payload) {
  return request(`/api/ticket/tickets/${id}/`, { method: 'PATCH', body: payload });
}

export async function changeStatus(id, statusValue) {
  return request(`/api/ticket/tickets/${id}/status/`, {
    method: 'PATCH',
    body: { status: statusValue, userConfirmed: true },
  });
}

export async function listComments(ticketId) {
  return request(`/api/ticket/tickets/${ticketId}/comments/`);
}

export async function addComment(ticketId, payload) {
  return request(`/api/ticket/tickets/${ticketId}/comments/`, {
    method: 'POST',
    body: { userConfirmed: true, ...payload },
  });
}

export async function postAssistantChat(body) {
  return request('/api/assistant/chat/', { method: 'POST', body });
}

export async function exportTicketsCsv(createdBy) {
  const url = buildUrl(`/api/ticket/tickets/export/?createdBy=${createdBy}`);
  const headers = { Accept: 'text/csv, application/json' };
  if (actorUserId != null) {
    headers[ACTOR_HEADER] = String(actorUserId);
  }
  const response = await fetch(url, { headers });

  if (!response.ok) {
    const json = await parseJsonResponse(response);
    const { message } = parseApiError(json, 'Export failed.');
    throw new ApiError(message, json?.errors ?? null, response.status);
  }

  const blob = await response.blob();
  const disposition = response.headers.get('Content-Disposition') || '';
  const filenameMatch = disposition.match(/filename="([^"]+)"/);
  const filename = filenameMatch?.[1] || `tickets-created-by-${createdBy}.csv`;

  return { blob, filename };
}

export function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}