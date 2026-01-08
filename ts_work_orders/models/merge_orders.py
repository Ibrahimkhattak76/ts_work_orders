from odoo import models, fields, api, _
from odoo.exceptions import UserError


class WorkOrderMerge(models.Model):
    _name = 'work.order.merge'
    _description = 'Merged Work Order Data'
    _rec_name = 'name'

    name = fields.Char(string='Merge Reference', required=True, copy=False, readonly=True, default='New')
    work_order_numbers = fields.Char(string='Work Order Numbers', readonly=True,
                                     help='Comma-separated list of merged work order numbers')
    merged_actual_amount = fields.Monetary(
        string='Total Merged Actual Amount',
        currency_field='currency_id',
        readonly=True
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id.id,
        readonly=True
    )
    work_order_ids = fields.Many2many(
        'work.order.section',
        string='Merged Work Order Sections',
        readonly=True,
        help='Work order sections that were merged into this record.'
    )
    merged_line_ids = fields.One2many(
        'work.order.merge.line',
        'merge_id',
        string='Merged Service Lines',
        readonly=True
    )

    @api.model
    def create(self, vals_list):
        # Handle both dict and list of dicts
        if isinstance(vals_list, dict):
            vals_list = [vals_list]

        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('work.order.merge') or 'New'

        return super().create(vals_list)


class WorkOrderMergeLine(models.Model):
    _name = 'work.order.merge.line'
    _description = 'Merged Work Order Line'

    merge_id = fields.Many2one('work.order.merge', string='Merge Record', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Product', required=True, readonly=True)
    item_code = fields.Char(string='Item Code', readonly=True)
    description = fields.Text(string='Description', readonly=True)
    uom = fields.Many2one('uom.uom', string='UOM', readonly=True)
    total_qty = fields.Float(string='Total Quantity', readonly=True)
    total_value = fields.Monetary(string='Total Value', currency_field='currency_id', readonly=True)
    currency_id = fields.Many2one(
        'res.currency',
        related='merge_id.currency_id',
        readonly=True
    )
