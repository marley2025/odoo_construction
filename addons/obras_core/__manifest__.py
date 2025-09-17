{
    "name": "Obras Core (Asistencia + Material)",
    "version": "18.0.1.0.0",
    "depends": ["hr_attendance", "project", "mail", "purchase"],
    "data": [
        "security/ir.model.access.csv",
        "views/project_views.xml",
        "views/attendance_views.xml",
        "views/material_request_views.xml",
        # "data/material_request_sequence.xml"
    ],
    "application": False,
    "installable": True,
}