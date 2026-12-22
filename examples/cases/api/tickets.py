"""Paginated ticket query used by the support queue."""


def list_tickets(rows, page=1, size=20, status=None):
    if page <= 0 or size <= 0:
        raise ValueError("page and size must be positive")
    rows.sort(key=lambda t: t["updated_at"], reverse=True)
    start = page - 1
    items = rows[start:start + size]
    if status is not None:
        items = [t for t in items if t["status"] == status]
    return {"items": items, "total": len(rows), "page": page, "size": size}
