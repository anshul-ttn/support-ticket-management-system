export class ApiError extends Error {
  constructor(message, errors = null, status = null) {
    super(message);
    this.name = 'ApiError';
    this.errors = errors;
    this.status = status;
  }
}

export function parseApiError(body, fallbackMessage = 'Request failed.') {
  if (!body || typeof body !== 'object') {
    return { message: fallbackMessage, fieldLines: [] };
  }

  const message = body.message || fallbackMessage;
  const fieldLines = [];

  if (body.errors && typeof body.errors === 'object') {
    for (const [field, value] of Object.entries(body.errors)) {
      if (field === 'detail') {
        continue;
      }
      if (Array.isArray(value)) {
        value.forEach((item) => fieldLines.push(`${field}: ${item}`));
      } else if (typeof value === 'string') {
        fieldLines.push(`${field}: ${value}`);
      }
    }
  }

  return { message, fieldLines };
}

export function formatApiError(error) {
  if (error instanceof ApiError) {
    const { fieldLines } = parseApiError({
      message: error.message,
      errors: error.errors,
    });
    return { message: error.message, fieldLines };
  }

  return {
    message: error?.message || 'Something went wrong.',
    fieldLines: [],
  };
}
