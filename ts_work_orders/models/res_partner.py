from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_seco = fields.Boolean(string="Is Seco")
