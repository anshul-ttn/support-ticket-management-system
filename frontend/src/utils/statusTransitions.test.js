import { describe, expect, it } from 'vitest';
import {
  ALLOWED_STATUS_TRANSITIONS,
  getAllowedStatusTransitions,
} from './statusTransitions';

describe('getAllowedStatusTransitions', () => {
  it('matches backend transition matrix for open', () => {
    expect(getAllowedStatusTransitions('open')).toEqual(['in_progress', 'cancelled']);
  });

  it('matches backend transition matrix for in_progress', () => {
    expect(getAllowedStatusTransitions('in_progress')).toEqual(['resolved', 'cancelled']);
  });

  it('matches backend transition matrix for resolved', () => {
    expect(getAllowedStatusTransitions('resolved')).toEqual(['closed']);
  });

  it('returns empty for terminal states', () => {
    expect(getAllowedStatusTransitions('closed')).toEqual([]);
    expect(getAllowedStatusTransitions('cancelled')).toEqual([]);
  });

  it('covers all statuses defined in backend', () => {
    const backendStatuses = Object.keys(ALLOWED_STATUS_TRANSITIONS);
    expect(backendStatuses).toEqual([
      'open',
      'in_progress',
      'resolved',
      'closed',
      'cancelled',
    ]);
  });
});
