import threading
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..models.database import db_session
from ..models.schemas import MessageSend, MessageBulkSend, MessageOut
from ..services.sms_service import get_sms_provider

router = APIRouter(prefix="/messages", tags=["Messages"])


def _send_sms_async(message_id: int, recipients: list[dict], content: str):
    provider = get_sms_provider()
    with db_session() as conn:
        for r in recipients:
            result = provider.send(r["phone"], content)
            if result.success:
                conn.execute(
                    "UPDATE message_recipients SET status = 'sent', provider_id = ?, sent_at = ? WHERE id = ?",
                    (result.provider_id, datetime.utcnow().isoformat(), r["id"])
                )
            else:
                conn.execute(
                    "UPDATE message_recipients SET status = 'failed', error = ? WHERE id = ?",
                    (result.error, r["id"])
                )

        sent_count = conn.execute(
            "SELECT COUNT(*) as c FROM message_recipients WHERE message_id = ? AND status = 'sent'", (message_id,)
        ).fetchone()["c"]
        failed_count = conn.execute(
            "SELECT COUNT(*) as c FROM message_recipients WHERE message_id = ? AND status = 'failed'", (message_id,)
        ).fetchone()["c"]

        status = "sent" if failed_count == 0 else "partial" if sent_count > 0 else "failed"
        conn.execute(
            "UPDATE messages SET status = ?, recipient_count = ?, sent_at = ? WHERE id = ?",
            (status, sent_count, datetime.utcnow().isoformat(), message_id)
        )


@router.get("/", response_model=list[MessageOut])
def list_messages(limit: int = Query(50, ge=1, le=200)):
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM messages ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


@router.get("/{message_id}", response_model=MessageOut)
def get_message(message_id: int):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Message non trouvé")
        return dict(row)


@router.get("/{message_id}/recipients")
def get_message_recipients(message_id: int):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Message non trouvé")
        recipients = conn.execute(
            """SELECT mr.*, c.name as client_name
               FROM message_recipients mr
               JOIN clients c ON c.id = mr.client_id
               WHERE mr.message_id = ?
               ORDER BY mr.id""",
            (message_id,)
        ).fetchall()
        return [dict(r) for r in recipients]


@router.post("/send", response_model=MessageOut, status_code=201)
def send_message(data: MessageSend):
    with db_session() as conn:
        # Déterminer les destinataires
        if data.recipient_ids:
            placeholders = ",".join("?" * len(data.recipient_ids))
            query = f"SELECT * FROM clients WHERE id IN ({placeholders}) AND active = 1"
            clients = conn.execute(query, data.recipient_ids).fetchall()
        elif data.tags:
            tag_list = [t.strip() for t in data.tags.split(",") if t.strip()]
            conditions = " OR ".join(["tags LIKE ?" for _ in tag_list])
            params = [f"%{t}%" for t in tag_list]
            clients = conn.execute(f"SELECT * FROM clients WHERE active = 1 AND ({conditions})", params).fetchall()
        else:
            clients = conn.execute("SELECT * FROM clients WHERE active = 1").fetchall()

        if not clients:
            raise HTTPException(status_code=400, detail="Aucun destinataire trouvé")

        # Créer le message
        cursor = conn.execute(
            "INSERT INTO messages (content, recipient_count, status) VALUES (?, ?, 'sending')",
            (data.content, len(clients))
        )
        message_id = cursor.lastrowid

        # Créer les entrées destinataires
        recipients = []
        for c in clients:
            rc = conn.execute(
                "INSERT INTO message_recipients (message_id, client_id, phone) VALUES (?, ?, ?)",
                (message_id, c["id"], c["phone"])
            )
            recipients.append({"id": rc.lastrowid, "phone": c["phone"]})

        row = dict(conn.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone())

    thread = threading.Thread(target=_send_sms_async, args=(message_id, recipients, data.content))
    thread.daemon = True
    thread.start()

    return row


@router.post("/bulk", response_model=MessageOut, status_code=201)
def send_bulk_message(data: MessageBulkSend):
    with db_session() as conn:
        cursor = conn.execute(
            "INSERT INTO messages (content, recipient_count, status) VALUES (?, ?, 'sending')",
            (data.content, len(data.phones))
        )
        message_id = cursor.lastrowid

        recipients = []
        for phone in data.phones:
            # Chercher ou créer le client
            client = conn.execute("SELECT id FROM clients WHERE phone = ?", (phone,)).fetchone()
            client_id = client["id"] if client else None
            if not client_id:
                rc = conn.execute(
                    "INSERT INTO clients (name, phone) VALUES (?, ?)",
                    (phone, phone)
                )
                client_id = rc.lastrowid

            rc = conn.execute(
                "INSERT INTO message_recipients (message_id, client_id, phone) VALUES (?, ?, ?)",
                (message_id, client_id, phone)
            )
            recipients.append({"id": rc.lastrowid, "phone": phone})

        row = dict(conn.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone())

    thread = threading.Thread(target=_send_sms_async, args=(message_id, recipients, data.content))
    thread.daemon = True
    thread.start()

    return row


@router.get("/stats/overview")
def get_stats():
    with db_session() as conn:
        total_clients = conn.execute("SELECT COUNT(*) as c FROM clients WHERE active = 1").fetchone()["c"]
        total_messages = conn.execute("SELECT COUNT(*) as c FROM messages").fetchone()["c"]
        total_sent = conn.execute("SELECT COALESCE(SUM(recipient_count), 0) as c FROM messages WHERE status IN ('sent', 'partial')").fetchone()["c"]
        failed = conn.execute("SELECT COUNT(*) as c FROM messages WHERE status = 'failed'").fetchone()["c"]
        return {
            "total_clients": total_clients,
            "total_messages": total_messages,
            "total_sms_sent": total_sent,
            "failed_messages": failed
        }
