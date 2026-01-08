from odoo import models, fields


class WorkBranch(models.Model):
    _name = 'work.branch'
    _description = 'Work Branch'

    name = fields.Char('Name', required=True)
