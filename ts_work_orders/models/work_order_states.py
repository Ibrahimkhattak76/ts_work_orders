from odoo import models, fields, api


class WorkOrderStateTracking(models.Model):
    _name = 'work.order.state.tracking'
    _description = 'Work Order State Tracking'
    _order = 'date desc, id desc'

    work_order_id = fields.Many2one(
        'work.order.section',
        string='Work Order',
        required=True,
        ondelete='cascade'
    )

    # Only track these 4 approval states
    state = fields.Selection([
        ('notification_approval', 'Notification Approval'),
        ('work_order_approval', 'Work Order Approval'),
        ('po_approval', 'PO Approval'),
        ('final_payment_approval', 'Final Payment Approval'),
    ], string='State', required=True)

    # Only 3 substates
    sub_state = fields.Selection([
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('not_approved', 'Not Approved'),
    ], string='Sub State', required=True, default='pending')

    approved_by = fields.Char(string='Approved By', required=True)
    date = fields.Datetime(string='Date', required=True, default=fields.Datetime.now)