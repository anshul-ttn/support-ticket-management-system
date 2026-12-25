"""CSV export helpers for tickets."""

import csv
from io import StringIO

CSV_COLUMNS = [
    "id",
    "title",
    "description",
    "priority",
    "status",
    "assignedToId",
    "assignedToName",
    "assignedToEmail",
    "createdById",
    "createdByName",
    "createdByEmail",
    "createdAt",
    "updatedAt",
]


def _format_datetime(value):
    if value is None:
        return ""
    return value.isoformat()


def build_tickets_csv(queryset) -> str:
    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_COLUMNS)

    for ticket in queryset:
        assigned = ticket.assigned_to
        creator = ticket.created_by
        writer.writerow(
            [
                ticket.id,
                ticket.title,
                ticket.description,
                ticket.priority,
                ticket.status,
                assigned.id if assigned else "",
                assigned.name if assigned else "",
                assigned.email if assigned else "",
                creator.id,
                creator.name,
                creator.email,
                _format_datetime(ticket.created_at),
                _format_datetime(ticket.updated_at),
            ]
        )

    return buffer.getvalue()
