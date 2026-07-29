# UI Flow

Screens, routes, and user journeys in the Ticket Desk frontend.

## Purpose

Maps what the user sees and how they move between pages.

## Routes

| Path | Page | File |
| --- | --- | --- |
| `/` | Ticket list | `frontend/src/pages/TicketList.jsx` |
| `/tickets/new` | Create ticket | `frontend/src/pages/TicketCreate.jsx` |
| `/tickets/:id` | Ticket detail | `frontend/src/pages/TicketDetail.jsx` |

Defined in `frontend/src/App.jsx`.

## Layout

All pages share a common layout (`frontend/src/components/Layout.jsx`) with:

- App title ("Ticket Desk")
- **User switcher** — pick who you are acting as (header dropdown)
- Navigation link back to ticket list

## User journey: create a ticket

```mermaid
flowchart LR
    List["Ticket list /"] --> New["Create /tickets/new"]
    New --> Fill["Fill form"]
    Fill --> Submit["Submit"]
    Submit --> Detail["Detail /tickets/:id"]
```

1. User clicks "New ticket" on the list page.
2. Fills in title, description, priority, assignee.
3. Submits — API creates ticket with current user as `createdBy`.
4. Redirected to the new ticket's detail page.

## User journey: update and comment

```mermaid
flowchart LR
    List["Ticket list /"] --> Detail["Detail /tickets/:id"]
    Detail --> Edit["Edit fields"]
    Detail --> Status["Change status"]
    Detail --> Comment["Add comment"]
    Detail --> Export["Export CSV"]
```

On the detail page the user can:

- Edit title, description, priority, assignee (save via PATCH).
- Change status (only valid next statuses shown).
- Add a comment (appears in the comment list).
- Export CSV (only tickets created by current user).

## User journey: handle errors

1. User triggers an invalid action (e.g. bad status transition).
2. API returns error envelope with `message` and `errors`.
3. `ErrorToast` shows the summary and field errors.
4. Toast auto-dismisses after 5 seconds.

**Where:** `frontend/src/components/ErrorToast.jsx`, `frontend/src/utils/parseApiError.js`

## Status picker behaviour

- Frontend reads current ticket status.
- `statusTransitions.js` returns only allowed next statuses.
- Invalid options are never shown in the dropdown.

## User switcher

- Loads users from `GET /api/ticket/users/`.
- Selected user stored in React context + `localStorage`.
- Affects `createdBy` on new tickets, comment author, and CSV export filter.

**Where:** `frontend/src/context/CurrentUserContext.jsx`, `frontend/src/components/UserSwitcher.jsx`

## Related files

- [`requirements-analysis.md`](requirements-analysis.md)
- [`design-notes.md`](design-notes.md)
- [`../../frontend/src/App.jsx`](../../frontend/src/App.jsx)
