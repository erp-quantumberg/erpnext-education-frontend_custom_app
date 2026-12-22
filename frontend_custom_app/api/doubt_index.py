import hashlib
import json

import frappe
from frappe.utils import cstr

from frontend_custom_app.api import doubt_provider


def _clean_text(text):
    text = cstr(text or "").replace("\r\n", "\n").replace("\r", "\n")
    return text.strip()


def _hash(text):
    return hashlib.sha256(cstr(text or "").encode("utf-8")).hexdigest()


def _get_settings():
    if not frappe.db.exists("DocType", "Ask Doubt Settings"):
        return {}
    doc = frappe.get_single("Ask Doubt Settings")
    data = doc.as_dict()
    try:
        data["api_key"] = doc.get_password("api_key") or ""
    except Exception:
        data["api_key"] = cstr(data.get("api_key") or "")
    try:
        data["embedding_api_key"] = doc.get_password("embedding_api_key") or ""
    except Exception:
        data["embedding_api_key"] = cstr(data.get("embedding_api_key") or "")
    return data


def _safe_source_text(source):
    from frontend_custom_app.api.doubts import _source_text
    return _source_text(source)


def _chunk_text(text, chunk_size=900, overlap=120):
    from frontend_custom_app.api.doubts import _chunk_text as split
    return split(text, chunk_size, overlap)


def rebuild_source(source_name, settings=None):
    """Rebuild stored text chunks + optional embeddings for one Doubt Knowledge Source."""
    settings = settings or _get_settings()
    if not int(settings.get("rebuild_chunks_on_save") or 1):
        return {"ok": True, "skipped": True, "chunks": 0}

    source = frappe.get_doc("Doubt Knowledge Source", source_name)
    if not int(source.get("enabled") or 0):
        frappe.db.delete("Doubt Knowledge Chunk", {"source": source_name})
        return {"ok": True, "chunks": 0, "disabled": True}

    text = _safe_source_text(source.as_dict())
    size = int(settings.get("chunk_size") or 900)
    chunks = _chunk_text(text, size, max(80, size // 8))
    if not chunks:
        frappe.db.delete("Doubt Knowledge Chunk", {"source": source_name})
        return {"ok": True, "chunks": 0}

    # remove old chunks
    frappe.db.delete("Doubt Knowledge Chunk", {"source": source_name})

    model = cstr(settings.get("embedding_model") or "").strip()
    vectors = doubt_provider.get_embeddings(settings, chunks, model) if model else []

    common = {
        "source": source_name,
        "standard": cstr(source.get("standard") or ""),
        "division": cstr(source.get("division") or ""),
        "source_title": cstr(source.get("title") or ""),
        "subject": cstr(source.get("subject") or ""),
        "topic": cstr(source.get("topic") or ""),
    }

    rows = []
    for i, chunk in enumerate(chunks):
        row = dict(common)
        row.update({
            "doctype": "Doubt Knowledge Chunk",
            "chunk_no": i + 1,
            "content_hash": _hash(chunk),
            "chunk_text": chunk[:100000],
            "embedding_model": model if vectors else "",
            "embedding_json": json.dumps(vectors[i]) if i < len(vectors) else "",
        })
        rows.append(row)

    for row in rows:
        frappe.get_doc(row).insert(ignore_permissions=True)

    frappe.db.commit()
    return {"ok": True, "chunks": len(rows), "embedded": len(vectors), "embedding_model": model if vectors else ""}


def rebuild_all(settings=None):
    settings = settings or _get_settings()
    names = frappe.get_all("Doubt Knowledge Source", filters={"enabled": 1}, pluck="name")
    total = 0
    embedded = 0
    for n in names:
        res = rebuild_source(n, settings)
        total += int(res.get("chunks") or 0)
        embedded += int(res.get("embedded") or 0)
    return {"ok": True, "sources": len(names), "chunks": total, "embedded": embedded}


def delete_source_chunks(source_name):
    frappe.db.delete("Doubt Knowledge Chunk", {"source": source_name})
