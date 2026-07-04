import frappe

@frappe.whitelist(allow_guest=True, xss_safe=True)
def log_booking_attempt(session_id, status, step, payload):
    import json
    try:
        data = json.loads(payload) if isinstance(payload, str) else payload
        doc = frappe.new_doc("Communication")
        doc.communication_type = "Comment"
        doc.subject = f"[Booking Audit] {status.upper()} — Session {session_id}"
        doc.content = f"""
<b>Session ID:</b> {session_id}<br>
<b>Status:</b> {status}<br>
<b>Step Reached:</b> {step}<br>
<b>Timestamp:</b> {data.get('timestamp','')}<br>
<b>Device:</b> {data.get('device','')}<br>
<hr>
<b>Vehicle:</b> {data.get('vehicle','')}<br>
<b>Pickup:</b> {data.get('pickup','')}<br>
<b>Return:</b> {data.get('returnLoc','')}<br>
<b>Days:</b> {data.get('days','')}<br>
<b>Total:</b> {data.get('total','')}<br>
<hr>
<b>Name:</b> {data.get('customer','')}<br>
<b>Email:</b> {data.get('email','')}<br>
<b>Phone:</b> {data.get('phone','')}<br>
<b>Nationality:</b> {data.get('nationality','')}<br>
<b>Booking ID:</b> {data.get('bookingId','')}<br>
        """.strip()
        doc.sent_or_received = "Received"
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"status": "ok"}
    except Exception as e:
        frappe.log_error(str(e), "Booking Audit Error")
        return {"status": "error", "message": str(e)}

@frappe.whitelist(allow_guest=True)
def get_booking_attempts():
    try:
        records = frappe.get_all(
            "Communication",
            filters=[["subject", "like", "%Booking Audit%"]],
            fields=["name", "subject", "content", "creation"],
            limit=500,
            order_by="creation desc"
        )
        return {"status": "ok", "data": records}
    except Exception as e:
        return {"status": "error", "message": str(e)}