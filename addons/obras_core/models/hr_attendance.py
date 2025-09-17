from odoo import models, fields, api, _
from math import radians, sin, cos, asin, sqrt

def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    dlat = radians(lat2-lat1); dlon = radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2 * R * asin(sqrt(a))

class HrAttendance(models.Model):
    _inherit = "hr.attendance"
    check_lat = fields.Float()
    check_lon = fields.Float()
    check_accuracy_m = fields.Float()
    project_id = fields.Many2one("project.project", string="Obra")

class GeoAttendanceWizard(models.TransientModel):
    _name = "geo.attendance.wizard"
    _description = "Check-in/out geolocalizado"

    def _validate_geofence(self, project, lat, lon, accuracy):
        if not (project.latitude and project.longitude and project.geo_radius_m):
            return False, _("La obra no tiene geocerca configurada.")
        dist = haversine_m(lat, lon, project.latitude, project.longitude)
        margin = max(accuracy or 0, 0) + 15
        if dist > (project.geo_radius_m + margin):
            return False, _("Fuera de la zona de obra.")
        return True, None

    def geo_check(self, employee_id, project_id, action, lat, lon, accuracy_m=0):
        emp = self.env["hr.employee"].browse(employee_id)
        proj = self.env["project.project"].browse(project_id)
        ok, reason = self._validate_geofence(proj, lat, lon, accuracy_m)
        if not ok:
            return {"ok": False, "reason": reason}
        if action == "check_in":
            self.env["hr.attendance"].create({
                "employee_id": emp.id,
                "check_in": fields.Datetime.now(),
                "check_lat": lat, "check_lon": lon,
                "check_accuracy_m": accuracy_m,
                "project_id": proj.id,
            })
            return {"ok": True}
        # check_out
        att = self.env["hr.attendance"].search([
            ("employee_id","=",emp.id), ("check_out","=",False)
        ], limit=1)
        if not att:
            return {"ok": False, "reason": _("No hay entrada abierta.")}
        att.write({
            "check_out": fields.Datetime.now(),
            "check_lat": lat, "check_lon": lon,
            "check_accuracy_m": accuracy_m,
        })
        return {"ok": True}
