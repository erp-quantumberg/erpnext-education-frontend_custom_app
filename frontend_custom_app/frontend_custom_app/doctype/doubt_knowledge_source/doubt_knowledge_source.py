import frappe
from frappe.model.document import Document


class DoubtKnowledgeSource(Document):
    def after_insert(self):
        self._rebuild_index()

    def on_update(self):
        self._rebuild_index()

    def on_trash(self):
        try:
            from frontend_custom_app.api.doubt_index import delete_source_chunks
            delete_source_chunks(self.name)
        except Exception:
            pass

    def _rebuild_index(self):
        # Best effort: indexing must never break saving a note/book.
        # Chunks + optional embeddings are stored in Doubt Knowledge Chunk.
        try:
            from frontend_custom_app.api.doubt_index import rebuild_source
            rebuild_source(self.name)
        except Exception:
            frappe.log_error(frappe.get_traceback(), "Ask Doubt: chunk indexing failed")
