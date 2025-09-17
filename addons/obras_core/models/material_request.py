from odoo import models, fields, api, _

class ObraMaterialRequest(models.Model):
    _name = "obra.material.request"
    _description = "Solicitud de material de obra"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(default=lambda self: self.env["ir.sequence"].next_by_code("obra.material.request"), readonly=True)
    project_id = fields.Many2one("project.project", required=True, tracking=True)
    employee_id = fields.Many2one("hr.employee", required=True, tracking=True)
    product_name = fields.Char(required=True, tracking=True)  # simple y libre (cemento 25kg, varilla 3/8)
    qty = fields.Float(required=True, default=1.0, tracking=True)
    uom = fields.Selection([("kg","kg"),("m","m"),("m2","m²"),("m3","m³"),("piece","pieza"),("pack","paquete")],
                           default="pack", tracking=True)
    urgency = fields.Selection([("today","Hoy"),("24h","24h"),("48h","48h"),("scheduled","Programado")],
                               default="24h", tracking=True)
    state = fields.Selection([
        ("draft","Borrador"),("to_approve","En aprobación"),("approved","Aprobada"),
        ("quoting","Cotizando"),("ordered","Ordenado"),("received","Recibido"),("rejected","Rechazado")
    ], default="draft", tracking=True)
    note = fields.Text()
    quote_payload = fields.Json()   # aquí guardamos las 3 opciones del agente IA

    def action_submit(self):
        self.write({"state":"to_approve"})

    def action_approve(self):
        self.write({"state":"approved"})
        # Hook al agente IA (luego se reemplaza por tu microservicio real)
        self.action_request_quote()

    def action_request_quote(self):
        # Aquí llamarías a tu servicio /obras/ai/quote con product_name/qty/uom/ubicación
        # De momento, simulamos 3 opciones:
        options = [
            {"supplier":"Chadwicks","unit_price_eur_incl_vat":7.95,"per_base_unit_eur":0.318,"lead_time_days":1,"total_eur":159.0,"option":"delivery"},
            {"supplier":"Screwfix","unit_price_eur_incl_vat":8.2,"per_base_unit_eur":0.328,"lead_time_days":2,"total_eur":164.0,"option":"delivery"},
            {"supplier":"Brooks","unit_price_eur_incl_vat":8.0,"per_base_unit_eur":0.320,"lead_time_days":3,"total_eur":160.0,"option":"click_collect"},
        ]
        self.write({"state":"quoting","quote_payload": options})

    def action_order_best(self):
        # Escoge la primera opción; crea purchase.order sencillo
        if not self.quote_payload:
            return
        supplier = self.quote_payload[0]["supplier"]
        partner = self.env["res.partner"].search([("name","=",supplier)], limit=1)
        if not partner:
            partner = self.env["res.partner"].create({"name": supplier})
        po = self.env["purchase.order"].create({
            "partner_id": partner.id,
            "origin": self.name,
        })
        self.env["purchase.order.line"].create({
            "order_id": po.id,
            "name": self.product_name,
            "product_qty": self.qty,
            "price_unit": self.quote_payload[0]["unit_price_eur_incl_vat"],
            "product_uom": self.env.ref("uom.product_uom_unit").id,
            "date_planned": fields.Datetime.now(),
        })
        self.write({"state":"ordered"})
        self.message_post(body=_("Orden de compra creada: %s") % po.name)
