from __future__ import annotations

import uuid

from django.db import transaction

from assistant.models import ConversationMessage, ConversationSession
from ticket.models import User


def get_or_create_session(
    *, actor: User, session_id: str | None
) -> ConversationSession:
    if session_id:
        try:
            sid = uuid.UUID(str(session_id))
        except ValueError as exc:
            raise ValueError("Invalid sessionId.") from exc
        session = ConversationSession.objects.filter(pk=sid, actor_user=actor).first()
        if session:
            return session
        raise ValueError("Session not found.")
    return ConversationSession.objects.create(actor_user=actor)


def load_history(session: ConversationSession, *, limit: int = 20) -> list[dict]:
    messages = session.messages.order_by("-created_at")[:limit]
    items = [
        {"role": m.role, "content": m.content} for m in reversed(list(messages))
    ]
    if session.summary:
        items.insert(0, {"role": "system", "content": f"Summary: {session.summary}"})
    return items


@transaction.atomic
def append_turn(
    session: ConversationSession,
    *,
    user_text: str,
    assistant_text: str,
    metadata: dict | None = None,
) -> None:
    ConversationMessage.objects.create(
        session=session, role=ConversationMessage.Role.USER, content=user_text
    )
    ConversationMessage.objects.create(
        session=session,
        role=ConversationMessage.Role.ASSISTANT,
        content=assistant_text,
        metadata=metadata or {},
    )
    session.save(update_fields=["updated_at"])


def maybe_summarize(session: ConversationSession, *, threshold: int = 12) -> None:
    count = session.messages.count()
    if count < threshold:
        return
    from assistant.llm import gemini_client
    from assistant.llm.gemini_client import GeminiNotConfiguredError

    try:
        recent = session.messages.order_by("-created_at")[:threshold]
        lines = [f"{m.role}: {m.content}" for m in reversed(list(recent))]
        summary = gemini_client.generate_text(
            system_instruction="Summarize the conversation briefly for future context.",
            user_text="\n".join(lines),
        )
        session.summary = summary
        session.save(update_fields=["summary", "updated_at"])
    except GeminiNotConfiguredError:
        pass