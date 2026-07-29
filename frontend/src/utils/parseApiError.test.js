import { describe, expect, it } from 'vitest';
import { parseApiError } from './parseApiError';

describe('parseApiError', () => {
  it('extracts message and string field errors', () => {
    const result = parseApiError({
      success: false,
      message: 'Validation failed.',
      errors: {
        status: "Cannot transition ticket status from 'open' to 'closed'.",
      },
    });

    expect(result.message).toBe('Validation failed.');
    expect(result.fieldLines).toEqual([
      "status: Cannot transition ticket status from 'open' to 'closed'.",
    ]);
  });

  it('extracts array field errors', () => {
    const result = parseApiError({
      message: 'Validation failed.',
      errors: {
        title: ['This field is required.'],
      },
    });

    expect(result.fieldLines).toEqual(['title: This field is required.']);
  });

  it('skips detail key in errors', () => {
    const result = parseApiError({
      message: 'User not found.',
      errors: { detail: 'User not found.' },
    });

    expect(result.fieldLines).toEqual([]);
  });

  it('uses fallback when body is empty', () => {
    const result = parseApiError(null, 'Request failed.');
    expect(result.message).toBe('Request failed.');
    expect(result.fieldLines).toEqual([]);
  });
});
