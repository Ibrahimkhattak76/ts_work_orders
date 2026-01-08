from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError


class WorkOrderSection(models.Model):
    _name = 'work.order.section'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'work_order_number'
    _order = 'wo_number desc'
    _description = 'Work Order Section'

    # work_order_section.py model mein ye fields add karo

    has_wo_attachments = fields.Boolean(
        string='Has WO Attachments',
        compute='_compute_has_attachments',
        store=True
    )

    has_inv_attachments = fields.Boolean(
        string='Has INV Attachments',
        compute='_compute_has_attachments',
        store=True
    )

    @api.depends('attachment_ids', 'inv_attachment_ids')
    def _compute_has_attachments(self):
        """Check if work order has attachments"""
        for record in self:
            record.has_wo_attachments = len(record.attachment_ids) > 0
            record.has_inv_attachments = len(record.inv_attachment_ids) > 0

    branch_id = fields.Many2one('work.branch', string="Branch", required=True)
    file_number = fields.Char('File Number', required=True)
    notify_number = fields.Char('Notification Number', copy=False, required=True, tracking=True)
    work_order_number = fields.Char('Work Order Number', copy=False, required=True, tracking=True)
    wo_number = fields.Char(string='WO Number', required=True, copy=False, readonly=True, default='New')
    work_type_id = fields.Many2one('work.type', string="Work Type", required=True)
    so_number = fields.Char('PO Number', copy=False, tracking=True)
    wo_create_date = fields.Date('PO Creation Date')
    sale_order_id = fields.Many2one('sale.order', string='Sale Order', readonly=True)
    create_date = fields.Date('Create Date')
    team_id = fields.Many2one('crm.team', string="Team", required=True)

    actual_amount = fields.Monetary(
        string='Actual Amount',
        compute='_compute_actual_amount',
        store=True,
        currency_field='currency_id'
    )
    # sale_order_status = fields.Selection(
    #     string='Sale Order Status',
    #     compute='_compute_sale_order_status',
    #     store=True,
    #     selection=[
    #         ('na', 'N/A'),
    #         ('draft', 'Quotation'),
    #         ('sent', 'Quotation Sent'),
    #         ('sale', 'Sales Order'),
    #         ('done', 'Locked'),
    #         ('cancel', 'Cancelled')
    #     ],
    #     default='na'
    # )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id.id
    )

    order_line_ids = fields.One2many(
        'work.order.line',
        'work_order_id',
        string='Order Lines'
    )
    attachment_ids = fields.One2many(
        'doc.attachment.lines',
        'work_order_id',
        string='Attachment Lines'
    )

    # Naya wala (add karo)
    inv_attachment_ids = fields.One2many(
        'inv.doc.attachment.lines',
        'inv_work_order_id',
        string='Invoice Attachment Lines'
    )
    material_line_ids = fields.One2many('material.work.order.line', 'work_order_id', string='Material Lines')

    state_tracking_ids = fields.One2many(
        'work.order.state.tracking',
        'work_order_id',
        string='State Tracking',
        readonly=True
    )

    state = fields.Selection([
        ('draft', 'Draft'),
        ('notification_approval', 'Notification Approval'),
        ('work_order_approval', 'Work Order Approval'),
        ('po_approval', 'PO Approval'),
        ('entry_sheet_approval', 'Entry Sheet Approval'),
        ('final_payment_approval', 'Final Payment Approval'),
        ('approved', 'Paid'),
        ('rejected', 'Rejected'),
    ], string='Status', default='draft', required=True, tracking=True)

    sale_order_count = fields.Integer(compute='_compute_sale_order_count', string='Sale Order Count')
    attachment_count = fields.Integer(string='Attachment Count', compute='_compute_attachment_count')
    invoice_status = fields.Selection([
        ('uninvoiced', 'Uninvoiced'),
        ('partial', 'Partially Invoiced'),
        ('invoiced', 'Fully Invoiced'),
    ], string='Invoice Status', compute='_compute_invoice_status', store=True)

    payment_status = fields.Selection([
        ('unpaid', 'Unpaid'),
        ('partial', 'Partially Paid'),
        ('paid', 'Fully Paid'),
    ], string='Payment Status', compute='_compute_payment_status', store=True)
    invoice_count = fields.Integer(string='Invoice Count', compute='_compute_invoice_count')
    payment_count = fields.Integer(string='Payment Count', compute='_compute_payment_count')

    @api.constrains('so_number')
    def _check_so_number(self):
        for rec in self:
            if rec.so_number:
                # only digits
                if not rec.so_number.isdigit():
                    raise ValidationError("so number Number must contain only digits.")

                # exactly 10 digits (min & max both 10)
                if len(rec.so_number) != 10:
                    raise ValidationError("so number Number must be exactly 10 digits.")

    @api.constrains('notify_number')
    def _check_notify_number(self):
        for rec in self:
            if rec.notify_number:
                # only digits
                if not rec.notify_number.isdigit():
                    raise ValidationError("Notification Number must contain only digits.")

                # exactly 10 digits (min & max both 10)
                if len(rec.notify_number) != 10:
                    raise ValidationError("Notification Number must be exactly 10 digits.")

    @api.constrains('work_order_number')
    def _check_work_order_number(self):
        for rec in self:
            if rec.work_order_number:
                # only digits & exactly 9 characters
                if not rec.work_order_number.isdigit():
                    raise ValidationError("Work Order Number must contain only digits.")

                if len(rec.work_order_number) < 9 or len(rec.work_order_number) > 9:
                    raise ValidationError("Work Order Number must be exactly 9 digits.")

    @api.depends('inv_attachment_ids')
    def _compute_invoice_count(self):
        """Compute the number of invoice attachments"""
        for record in self:
            # Invoice attachments count only
            record.invoice_count = len(record.inv_attachment_ids)

    def action_view_invoices(self):
        """Action to view invoice attachments"""
        self.ensure_one()

        if not self.inv_attachment_ids:
            raise UserError('No invoice attachments found for this Work Order.')

        return {
            'name': 'Invoice Attachments',
            'type': 'ir.actions.act_window',
            'res_model': 'inv.doc.attachment.lines',
            'view_mode': 'list,form',
            'domain': [('inv_work_order_id', '=', self.id)],
            'context': {'default_inv_work_order_id': self.id},
        }

    @api.depends('sale_order_id', 'sale_order_id.invoice_ids', 'sale_order_id.invoice_ids.matched_payment_ids')
    def _compute_payment_count(self):
        """Compute the number of payments linked to the invoices"""
        for record in self:
            if record.sale_order_id:
                invoices = record.sale_order_id.invoice_ids.filtered(
                    lambda inv: inv.state != 'cancel' and inv.move_type == 'out_invoice'
                )
                # Get all payments through matched_payment_ids
                payments = self.env['account.payment']
                for invoice in invoices:
                    payments |= invoice.matched_payment_ids
                record.payment_count = len(payments)
            else:
                record.payment_count = 0

    def action_view_payments(self):
        """Action to view payments related to the invoices"""
        self.ensure_one()
        if not self.sale_order_id:
            raise UserError('No Sale Order has been created for this Work Order.')

        invoices = self.sale_order_id.invoice_ids.filtered(
            lambda inv: inv.state != 'cancel' and inv.move_type == 'out_invoice'
        )

        if not invoices:
            raise UserError('No invoices found for this Work Order.')

        # Get all payments through matched_payment_ids
        payments = self.env['account.payment']
        for invoice in invoices:
            payments |= invoice.matched_payment_ids

        if not payments:
            raise UserError('No payments found for this Work Order.')

        return {
            'name': 'Payments',
            'type': 'ir.actions.act_window',
            'res_model': 'account.payment',
            'view_mode': 'list,form',
            'domain': [('id', 'in', payments.ids)],
            'context': {'create': False},
        }

    @api.depends('sale_order_id', 'sale_order_id.invoice_ids', 'sale_order_id.invoice_ids.payment_state')
    def _compute_payment_status(self):
        """Compute payment status based on sale order invoices payment state"""
        for record in self:
            if record.sale_order_id:
                # Get all valid invoices (not cancelled)
                invoices = record.sale_order_id.invoice_ids.filtered(
                    lambda inv: inv.state != 'cancel' and inv.move_type == 'out_invoice'
                )

                if not invoices:
                    record.payment_status = 'unpaid'
                else:
                    # Check payment states: 'not_paid', 'in_payment', 'paid', 'partial', 'reversed'
                    payment_states = invoices.mapped('payment_state')

                    if all(state == 'paid' for state in payment_states):
                        record.payment_status = 'paid'
                    elif any(state in ['paid', 'in_payment', 'partial'] for state in payment_states):
                        record.payment_status = 'partial'
                    else:
                        record.payment_status = 'unpaid'
            else:
                record.payment_status = 'unpaid'

    @api.depends('sale_order_id', 'sale_order_id.invoice_status')
    def _compute_invoice_status(self):
        """Compute invoice status based on sale order invoice status"""
        for record in self:
            if record.sale_order_id:
                # Sale order invoice_status: 'upselling', 'invoiced', 'to invoice', 'no'
                so_invoice_status = record.sale_order_id.invoice_status

                if so_invoice_status == 'invoiced':
                    record.invoice_status = 'invoiced'
                elif so_invoice_status in ['to invoice', 'upselling']:
                    # Check if there are any invoices created
                    invoices = record.sale_order_id.invoice_ids.filtered(
                        lambda inv: inv.state != 'cancel'
                    )
                    if invoices:
                        record.invoice_status = 'partial'
                    else:
                        record.invoice_status = 'uninvoiced'
                else:
                    record.invoice_status = 'uninvoiced'
            else:
                record.invoice_status = 'uninvoiced'

    @api.depends('attachment_ids')
    def _compute_attachment_count(self):
        for record in self:
            record.attachment_count = len(record.attachment_ids)

    def action_view_attachments(self):
        self.ensure_one()
        return {
            'name': 'Attachments',
            'type': 'ir.actions.act_window',
            'res_model': 'doc.attachment.lines',
            'view_mode': 'list,form',
            'domain': [('work_order_id', '=', self.id)],
            'context': {'default_work_order_id': self.id},
        }

    # @api.depends('sale_order_id', 'sale_order_id.state')
    # def _compute_sale_order_status(self):
    #     """Compute sale order status - N/A if not created, otherwise bring from sale.order"""
    #     for record in self:
    #         if record.sale_order_id:
    #             # Map sale order states to our selection
    #             so_state = record.sale_order_id.state
    #             # Ensure we only return valid selection values
    #             if so_state in ['draft', 'sent', 'sale', 'done', 'cancel']:
    #                 record.sale_order_status = so_state
    #             else:
    #                 record.sale_order_status = 'na'
    #         else:
    #             record.sale_order_status = 'na'

    @api.depends('order_line_ids', 'order_line_ids.qty', 'order_line_ids.price')
    def _compute_actual_amount(self):
        """Compute actual amount from service lines only"""
        for record in self:
            total = 0.0
            for line in record.order_line_ids:
                total += line.qty * line.price
            record.actual_amount = total

    def _compute_sale_order_count(self):
        """Compute the number of sale orders linked to this work order"""
        for record in self:
            record.sale_order_count = 1 if record.sale_order_id else 0

    def action_submit_notification(self):
        self.write({'state': 'notification_approval'})
        self._create_state_tracking('notification_approval', 'pending', 'System', fields.Datetime.now())

    def action_approve_notification(self):
        if not self.order_line_ids and not self.material_line_ids:
            raise UserError(
                'Cannot approve notification: No service or material lines found. Please add at least one line before approving.')

        self.write({'state': 'work_order_approval'})
        self._update_state_tracking('notification_approval', 'approved', self.env.user.name, fields.Datetime.now())
        self._create_state_tracking('work_order_approval', 'pending', 'System', fields.Datetime.now())

    def action_approve_work_order(self):
        self.write({'state': 'po_approval'})
        self._update_state_tracking('work_order_approval', 'approved', self.env.user.name, fields.Datetime.now())
        self._create_state_tracking('po_approval', 'pending', 'System', fields.Datetime.now())

    def action_approve_po(self):
        self.write({'state': 'entry_sheet_approval'})
        self._update_state_tracking('po_approval', 'approved', self.env.user.name, fields.Datetime.now())
        self._create_state_tracking('entry_sheet_approval', 'pending', 'System', fields.Datetime.now())

    def action_approve_entry_sheet(self):
        self.write({'state': 'final_payment_approval'})
        self._update_state_tracking('entry_sheet_approval', 'approved', self.env.user.name, fields.Datetime.now())
        self._create_state_tracking('final_payment_approval', 'pending', 'System', fields.Datetime.now())

    def action_reject_entry_sheet(self):
        self.write({'state': 'rejected'})
        self._update_state_tracking('entry_sheet_approval', 'not_approved', self.env.user.name, fields.Datetime.now())

    def action_complete_approve(self):
        """Complete all approvals and mark as fully approved"""
        # Update final payment approval tracking
        self._update_state_tracking('final_payment_approval', 'approved', self.env.user.name, fields.Datetime.now())

        # Move to approved state
        self.write({'state': 'approved'})

    def action_reset_to_draft(self):
        """Reset work order from rejected or approved state to draft"""
        # Reset to draft without creating tracking
        self.write({'state': 'draft'})

    # Reject actions - move to rejected state
    def action_reject_notification(self):
        self.write({'state': 'rejected'})
        self._update_state_tracking('notification_approval', 'not_approved', self.env.user.name, fields.Datetime.now())

    def action_reject_work_order(self):
        self.write({'state': 'rejected'})
        self._update_state_tracking('work_order_approval', 'not_approved', self.env.user.name, fields.Datetime.now())

    def action_reject_po(self):
        self.write({'state': 'rejected'})
        self._update_state_tracking('po_approval', 'not_approved', self.env.user.name, fields.Datetime.now())

    def action_create_so(self):
        """Create Sale Order from Work Order - can be called at any state"""
        if not self.order_line_ids and not self.material_line_ids:
            raise UserError(
                'Cannot create Sale Order: No service or material lines found. Please add at least one line before creating a Sale Order.')

        if self.sale_order_id:
            raise UserError('A Sale Order has already been created for this Work Order.')

        customer = self._get_customer()

        if not customer:
            raise UserError(
                'Cannot create Sale Order: No customer found. Please configure a customer for this branch.')

        so = self._create_sale_order(customer)

        # Trigger actual_amount computation
        self._compute_actual_amount()

        # Show success message and refresh view
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success',
                'message': f'Sale Order {so.name} has been created successfully!',
                'type': 'success',
                'sticky': False,
                'next': {
                    'type': 'ir.actions.act_window',
                    'res_model': self._name,
                    'res_id': self.id,
                    'views': [(False, 'form')],
                    'target': 'current',
                }
            }
        }

    def action_update_so(self):
        """Update existing Sale Order with current work order lines"""
        if not self.sale_order_id:
            raise UserError('No Sale Order exists to update. Please create a Sale Order first.')

        if not self.order_line_ids and not self.material_line_ids:
            raise UserError(
                'Cannot update Sale Order: No service or material lines found. Please add at least one line before updating.')

        # Get new lines
        so_lines = self._prepare_so_lines()

        # Get ALL existing lines (including those with 0 quantity)
        all_existing_lines = self.sale_order_id.order_line

        # Process each new line
        for line_vals in so_lines:
            line_data = line_vals[2]
            product_id = line_data.get('product_id')
            new_quantity = line_data.get('product_uom_qty', 0)

            if not product_id or new_quantity <= 0:
                continue

            # Find ALL existing lines for this product (including 0 quantity ones)
            existing_lines_for_product = all_existing_lines.filtered(
                lambda l: l.product_id.id == product_id
            )

            if existing_lines_for_product:
                # Take the FIRST existing line and update it
                existing_line = existing_lines_for_product[0]

                # If there are multiple lines for same product, set others to 0 quantity
                if len(existing_lines_for_product) > 1:
                    for extra_line in existing_lines_for_product[1:]:
                        if extra_line.product_uom_qty > 0:
                            extra_line.write({'product_uom_qty': 0})

                # Update the first line
                existing_line.write({
                    'product_uom_qty': new_quantity,
                    'price_unit': line_data.get('price_unit', 0),
                    'name': line_data.get('name', existing_line.name),
                    'discount': line_data.get('discount', 0),
                })

            else:
                # Product doesn't exist - create new line
                line_data['order_id'] = self.sale_order_id.id
                self.env['sale.order.line'].create(line_data)

        # Set quantity to 0 for products that are not in the new data
        new_product_ids = [
            line_vals[2].get('product_id')
            for line_vals in so_lines
            if line_vals[2].get('product_uom_qty', 0) > 0
        ]

        for line in all_existing_lines:
            if line.product_id.id not in new_product_ids and line.product_uom_qty > 0:
                line.write({'product_uom_qty': 0})

        # Trigger recomputation
        self.sale_order_id.write({})

        # Trigger actual_amount computation
        self._compute_actual_amount()

        # Success message
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success',
                'message': f'Sale Order {self.sale_order_id.name} updated!',
                'type': 'success',
                'sticky': False,
                'next': {
                    'type': 'ir.actions.act_window',
                    'res_model': self._name,
                    'res_id': self.id,
                    'views': [(False, 'form')],
                    'target': 'current',
                }
            }
        }

    def _create_state_tracking(self, state, sub_state, approved_by, date):
        """Create a new state tracking record - only for the 4 approval states"""
        # Only track these 4 states
        tracked_states = ['notification_approval', 'work_order_approval', 'po_approval', 'final_payment_approval']

        if state in tracked_states:
            return self.env['work.order.state.tracking'].create({
                'work_order_id': self.id,
                'state': state,
                'sub_state': sub_state,
                'approved_by': approved_by,
                'date': date,
            })

    def _update_state_tracking(self, state, sub_state, approved_by, date):
        """Update the latest tracking record for a specific state"""
        # Find the latest tracking record for this state with pending status
        tracking_records = self.env['work.order.state.tracking'].search([
            ('work_order_id', '=', self.id),
            ('state', '=', state),
            ('sub_state', '=', 'pending')
        ], order='id desc', limit=1)

        if tracking_records:
            tracking_records.write({
                'sub_state': sub_state,
                'approved_by': approved_by,
                'date': date,
            })
        else:
            # If no pending record found, create a new one
            self._create_state_tracking(state, sub_state, approved_by, date)

    def _create_sale_order(self, customer):
        """Create Sale Order from Work Order"""
        so_vals = {
            'partner_id': customer.id,
            'date_order': fields.Datetime.now(),
            'origin': self.wo_number,
            'note': f'Sale Order created from Work Order: {self.wo_number}\nFile Number: {self.file_number}\nNotification Number: {self.notify_number}',
            'order_line': self._prepare_so_lines(),
        }

        so = self.env['sale.order'].create(so_vals)

        self.write({
            'sale_order_id': so.id,
        })

        return so

    def _get_customer(self):
        """Get customer for the sale order - uses branch as customer"""
        partner = self.env['res.partner'].search([
            ('name', '=', self.branch_id.name)
        ], limit=1)

        if not partner:
            partner = self.env['res.partner'].create({
                'name': self.branch_id.name,
                'company_type': 'company',
                'is_company': True,
            })

        return partner

    def _prepare_so_lines(self):
        """Prepare sale order lines from service lines only (excludes material lines)"""
        so_lines = []

        # Add only service lines
        for line in self.order_line_ids:
            if line.qty > 0:
                so_line_vals = (0, 0, {
                    'product_id': line.product_id.id,
                    'name': line.description or line.product_id.name,
                    'product_uom_qty': line.qty,
                    'product_uom': line.product_id.uom_id.id,
                    'price_unit': line.price,
                })
                so_lines.append(so_line_vals)

        # Material lines are now excluded

        return so_lines

    def action_view_so(self):
        """Action to view the linked sale order"""
        self.ensure_one()
        if not self.sale_order_id:
            raise UserError('No Sale Order has been created for this Work Order.')

        return {
            'type': 'ir.actions.act_window',
            'name': 'Sale Order',
            'res_model': 'sale.order',
            'res_id': self.sale_order_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.model
    def create(self, vals_list):
        """Handle batch creation with sequence and duplicate checking."""
        records = []
        for vals in vals_list:
            # Handle sequence for wo_number
            if vals.get('wo_number', 'New') == 'New':
                vals['wo_number'] = self.env['ir.sequence'].next_by_code('work.order.section') or 'New'

            # Check for duplicate work_order_number
            if vals.get('work_order_number'):
                existing = self.search([('work_order_number', '=', vals['work_order_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

            records.append(vals)

        return super(WorkOrderSection, self).create(records)

    def write(self, vals):
        """Handle duplicate checking when updating work_order_number."""
        # Check for duplicate work_order_number when updating
        if vals.get('work_order_number'):
            for record in self:
                existing = self.search([
                    ('work_order_number', '=', vals['work_order_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

        return super(WorkOrderSection, self).write(vals)

    @api.model
    def create(self, vals_list):
        """Handle batch creation with sequence and duplicate checking."""
        records = []
        for vals in vals_list:
            if vals.get('wo_number', 'New') == 'New':
                vals['wo_number'] = self.env['ir.sequence'].next_by_code('work.order.section') or 'New'

            if vals.get('work_order_number'):
                existing = self.search([('work_order_number', '=', vals['work_order_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

            if vals.get('file_number'):
                existing = self.search([('file_number', '=', vals['file_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

            records.append(vals)

        return super(WorkOrderSection, self).create(records)

    def write(self, vals):
        """Handle duplicate checking when updating work_order_number or file_number."""
        if vals.get('work_order_number'):
            for record in self:
                existing = self.search([
                    ('work_order_number', '=', vals['work_order_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

        if vals.get('file_number'):
            for record in self:
                existing = self.search([
                    ('file_number', '=', vals['file_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

        return super(WorkOrderSection, self).write(vals)

    @api.model
    def create(self, vals_list):
        """Handle batch creation with sequence and duplicate checking."""
        records = []
        for vals in vals_list:
            # Handle sequence for wo_number
            if vals.get('wo_number', 'New') == 'New':
                vals['wo_number'] = self.env['ir.sequence'].next_by_code('work.order.section') or 'New'

            if vals.get('work_order_number'):
                existing = self.search([('work_order_number', '=', vals['work_order_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

            if vals.get('file_number'):
                existing = self.search([('file_number', '=', vals['file_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

            if vals.get('so_number'):
                existing = self.search([('so_number', '=', vals['so_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("PO Number '%s' already exists. Please use a unique PO Number.")
                        % vals['so_number'])

            records.append(vals)

        return super(WorkOrderSection, self).create(records)

    def write(self, vals):
        """Handle duplicate checking when updating work_order_number, file_number, or so_number."""
        if vals.get('work_order_number'):
            for record in self:
                existing = self.search([
                    ('work_order_number', '=', vals['work_order_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

        if vals.get('file_number'):
            for record in self:
                existing = self.search([
                    ('file_number', '=', vals['file_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

        if vals.get('so_number'):
            for record in self:
                existing = self.search([
                    ('so_number', '=', vals['so_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("PO Number '%s' already exists. Please use a unique PO Number.")
                        % vals['so_number'])

        return super(WorkOrderSection, self).write(vals)

    @api.model
    def create(self, vals_list):
        """Handle batch creation with sequence and duplicate checking."""
        records = []
        for vals in vals_list:
            # Handle sequence for wo_number
            if vals.get('wo_number', 'New') == 'New':
                vals['wo_number'] = self.env['ir.sequence'].next_by_code('work.order.section') or 'New'

            if vals.get('work_order_number'):
                existing = self.search([('work_order_number', '=', vals['work_order_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

            if vals.get('file_number'):
                existing = self.search([('file_number', '=', vals['file_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

            if vals.get('so_number'):
                existing = self.search([('so_number', '=', vals['so_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("PO Number '%s' already exists. Please use a unique PO Number.")
                        % vals['so_number'])

            if vals.get('notify_number'):
                existing = self.search([('notify_number', '=', vals['notify_number'])], limit=1)
                if existing:
                    raise UserError(
                        _("Notification Number '%s' already exists. Please use a unique Notification Number.")
                        % vals['notify_number'])

            records.append(vals)

        return super(WorkOrderSection, self).create(records)

    def write(self, vals):
        """Handle duplicate checking when updating work_order_number, file_number, so_number, or notify_number."""
        if vals.get('work_order_number'):
            for record in self:
                existing = self.search([
                    ('work_order_number', '=', vals['work_order_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("Work Order Number '%s' already exists. Please use a unique Work Order Number.")
                        % vals['work_order_number'])

        if vals.get('file_number'):
            for record in self:
                existing = self.search([
                    ('file_number', '=', vals['file_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("File Number '%s' already exists. Please use a unique File Number.")
                        % vals['file_number'])

        if vals.get('so_number'):
            for record in self:
                existing = self.search([
                    ('so_number', '=', vals['so_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("PO Number '%s' already exists. Please use a unique PO Number.")
                        % vals['so_number'])

        if vals.get('notify_number'):
            for record in self:
                existing = self.search([
                    ('notify_number', '=', vals['notify_number']),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise UserError(
                        _("Notification Number '%s' already exists. Please use a unique Notification Number.")
                        % vals['notify_number'])

        return super(WorkOrderSection, self).write(vals)

    # YE FUNCTION CLASS KE ANDAR HONA CHAHIYE - PROPER INDENTATION KE SAATH
    def action_merge_work_orders(self):
        """Server action to merge selected work order sections."""
        if not self:
            raise UserError('No work order sections selected for merging.')

        # Collect all service lines from selected records
        all_lines = self.mapped('order_line_ids')
        if not all_lines:
            raise UserError('No service order lines found in the selected work orders.')

        # Group lines by product_id
        line_groups = {}
        for line in all_lines:
            key = line.product_id.id
            if key not in line_groups:
                line_groups[key] = {
                    'product_id': line.product_id,
                    'item_code': line.item_code,
                    'description': line.description,
                    'uom': line.uom,
                    'total_qty': 0.0,
                    'total_value': 0.0,
                }
            line_groups[key]['total_qty'] += line.qty
            line_groups[key]['total_value'] += line.value

        # Sum actual amounts
        total_actual_amount = sum(self.mapped('actual_amount'))

        # Create merged lines
        merged_lines = []
        for group in line_groups.values():
            merged_lines.append((0, 0, {
                'product_id': group['product_id'].id,
                'item_code': group['item_code'],
                'description': group['description'],
                'uom': group['uom'].id,
                'total_qty': group['total_qty'],
                'total_value': group['total_value'],
            }))

        # Collect work_order_numbers
        work_order_numbers = ', '.join(self.mapped('work_order_number'))

        # Create the merge record
        merge_vals = {
            'merged_actual_amount': total_actual_amount,
            'work_order_ids': [(6, 0, self.ids)],
            'merged_line_ids': merged_lines,
            'work_order_numbers': work_order_numbers,
        }
        merge_record = self.env['work.order.merge'].create(merge_vals)

        # Return action to view the new merge record
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'work.order.merge',
            'res_id': merge_record.id,
            'view_mode': 'form',
            'target': 'current',
        }
