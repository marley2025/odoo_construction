from odoo import models, fields

class ProjectProject(models.Model):
    _inherit = "project.project"
    latitude = fields.Float(string="Latitud obra")
    longitude = fields.Float(string="Longitud obra")
    geo_radius_m = fields.Integer(string="Radio geocerca (m)", default=120)
