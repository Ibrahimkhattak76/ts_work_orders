from odoo import models, fields


class DocumentAttachment(models.Model):
    _name = 'inv.doc.attachment.lines'
    _description = 'Document Attachment Lines'
    _rec_name = 'inv_name'

    inv_name = fields.Char('Name', required=True)
    inv_attachments = fields.Binary('Attachments', attachment=True, required=True)
    sale_order_id = fields.Many2one('sale.order.line')
    inv_file_name = fields.Char('File Name')
    inv_work_order_id = fields.Many2one('work.order.section', string='Work Order', ondelete='cascade')
    inv_notes = fields.Text('Notes')
