from odoo import models, fields


class DocumentAttachment(models.Model):
    _name = 'doc.attachment.lines'
    _description = 'Document Attachment Lines'
    _rec_name = 'name'

    name = fields.Char('Name', required=True)
    attachments = fields.Binary('Attachments', attachment=True)
    file_name = fields.Char('File Name')
    work_order_id = fields.Many2one('work.order.section', string='Work Order', ondelete='cascade')
    notes = fields.Text('Notes')
