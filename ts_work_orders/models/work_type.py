from odoo import models, fields


class WorkType(models.Model):
    _name = 'work.type'
    _description = 'Work Type'

    name = fields.Char('Name', required=True)

