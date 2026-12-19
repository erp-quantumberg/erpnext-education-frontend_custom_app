import frappe

from frontend_custom_app.api.messages import ensure_all_members_group


def execute():
    ensure_all_members_group()
    frappe.db.commit()
