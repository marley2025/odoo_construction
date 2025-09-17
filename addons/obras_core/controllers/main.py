from odoo import http
from odoo.http import request

class ObrasApi(http.Controller):

    @http.route("/api/attendance/geo_check", type="json", auth="user", methods=["POST"], csrf=False)
    def geo_check(self, **payload):
        wiz = request.env["geo.attendance.wizard"].sudo()
        res = wiz.geo_check(
            payload.get("employee_id"),
            payload.get("project_id"),
            payload.get("action"),
            float(payload.get("lat")),
            float(payload.get("lon")),
            float(payload.get("accuracy_m") or 0),
        )
        return res

    @http.route("/api/material/request", type="json", auth="user", methods=["POST"], csrf=False)
    def material_request(self, **payload):
        rec = request.env["obra.material.request"].sudo().create({
            "project_id": payload.get("project_id"),
            "employee_id": payload.get("employee_id"),
            "product_name": payload.get("product_name"),
            "qty": payload.get("qty"),
            "uom": payload.get("uom"),
            "urgency": payload.get("urgency","24h"),
            "note": payload.get("note"),
        })
        rec.action_submit()
        return {"ok": True, "id": rec.id, "name": rec.name}

    @http.route("/api/material/approve", type="json", auth="user", methods=["POST"], csrf=False)
    def material_approve(self, **payload):
        rec = request.env["obra.material.request"].sudo().browse(int(payload["id"]))
        rec.action_approve()
        return {"ok": True}

    @http.route("/api/material/order_best", type="json", auth="user", methods=["POST"], csrf=False)
    def material_order_best(self, **payload):
        rec = request.env["obra.material.request"].sudo().browse(int(payload["id"]))
        rec.action_order_best()
        return {"ok": True}
