from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ..models.database import db_session
from ..models.schemas import ClientCreate, ClientUpdate, ClientOut

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("/", response_model=list[ClientOut])
def list_clients(
    tag: Optional[str] = Query(None, description="Filtrer par tag"),
    active_only: bool = Query(True, description="Uniquement les clients actifs")
):
    with db_session() as conn:
        query = "SELECT * FROM clients WHERE 1=1"
        params = []
        if active_only:
            query += " AND active = 1"
        if tag:
            query += " AND tags LIKE ?"
            params.append(f"%{tag}%")
        query += " ORDER BY created_at DESC"
        rows = conn.execute(query, params).fetchall()
        return [dict(r) | {"active": bool(r["active"])} for r in rows]


@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: int):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Client non trouvé")
        return dict(row) | {"active": bool(row["active"])}


@router.post("/", response_model=ClientOut, status_code=201)
def create_client(data: ClientCreate):
    with db_session() as conn:
        existing = conn.execute("SELECT id FROM clients WHERE phone = ?", (data.phone,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="Ce numéro existe déjà")
        cursor = conn.execute(
            "INSERT INTO clients (name, phone, tags) VALUES (?, ?, ?)",
            (data.name, data.phone, data.tags or "")
        )
        row = conn.execute("SELECT * FROM clients WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row) | {"active": bool(row["active"])}


@router.put("/{client_id}", response_model=ClientOut)
def update_client(client_id: int, data: ClientUpdate):
    with db_session() as conn:
        existing = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Client non trouvé")

        updates = {}
        if data.name is not None:
            updates["name"] = data.name
        if data.phone is not None:
            phone_check = conn.execute(
                "SELECT id FROM clients WHERE phone = ? AND id != ?", (data.phone, client_id)
            ).fetchone()
            if phone_check:
                raise HTTPException(status_code=409, detail="Ce numéro est déjà utilisé")
            updates["phone"] = data.phone
        if data.tags is not None:
            updates["tags"] = data.tags
        if data.active is not None:
            updates["active"] = int(data.active)

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(f"UPDATE clients SET {set_clause} WHERE id = ?", (*updates.values(), client_id))

        row = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
        return dict(row) | {"active": bool(row["active"])}


@router.delete("/{client_id}")
def delete_client(client_id: int):
    with db_session() as conn:
        result = conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Client non trouvé")
        return {"message": "Client supprimé"}


@router.post("/import")
def import_clients(clients: list[ClientCreate]):
    imported = 0
    skipped = 0
    with db_session() as conn:
        for c in clients:
            existing = conn.execute("SELECT id FROM clients WHERE phone = ?", (c.phone,)).fetchone()
            if existing:
                skipped += 1
                continue
            conn.execute(
                "INSERT INTO clients (name, phone, tags) VALUES (?, ?, ?)",
                (c.name, c.phone, c.tags or "")
            )
            imported += 1
    return {"imported": imported, "skipped": skipped, "total": len(clients)}
