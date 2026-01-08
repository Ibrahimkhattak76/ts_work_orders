from odoo import models, fields, api


class WorkOrderLines(models.Model):
    _name = 'work.order.line'
    _description = 'Work Order Line'

    work_order_id = fields.Many2one('work.order.section', string='Work Order', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Product', required=True, domain=[('type', '=', 'service')])
    item_code = fields.Char(string='Item Code')
    description = fields.Html(string='Description')
    uom = fields.Many2one('uom.uom', string='UOM')
    qty = fields.Float(string='QTY', default=1.0)
    in_progress_qty = fields.Float(string='In Progress QTY', default=0.0)
    price = fields.Float(string='Price', store=True)
    value = fields.Float(string='Value', compute='_compute_value', store=True)

    @api.depends('qty', 'price')
    def _compute_value(self):
        for record in self:
            record.value = (record.qty or 0.0) * (record.price or 0.0)

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.item_code = self.product_id.default_code
            self.description = self.product_id.description
            self.uom = self.product_id.uom_id
            self.price = self.product_id.lst_price

    @api.model
    def create(self, vals_list):
        """Handle creation with product defaults."""
        # Handle batch creation
        for vals in vals_list:
            if vals.get("product_id"):
                product = self.env['product.product'].browse(vals["product_id"])

                # Set defaults if not provided
                if product.default_code and "item_code" not in vals:
                    vals["item_code"] = product.default_code
                if product.description and "description" not in vals:
                    vals["description"] = product.description
                if product.uom_id and "uom" not in vals:
                    vals["uom"] = product.uom_id.id
                if "price" not in vals:
                    vals["price"] = product.lst_price

        return super().create(vals_list)

    def write(self, vals):
        """Handle product defaults when updating."""
        if vals.get("product_id"):
            product = self.env['product.product'].browse(vals["product_id"])

            # Set defaults if not being explicitly set
            if "item_code" not in vals and product.default_code:
                vals["item_code"] = product.default_code
            if "description" not in vals and product.description:
                vals["description"] = product.description
            if "uom" not in vals and product.uom_id:
                vals["uom"] = product.uom_id.id
            if "price" not in vals:
                vals["price"] = product.lst_price

        return super().write(vals)


class MaterialWorkOrderLine(models.Model):
    _name = 'material.work.order.line'
    _description = 'Material Work Order Line'

    work_order_id = fields.Many2one(
        'work.order.section',
        string='Work Order',
        required=True,
        ondelete='cascade'
    )

    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
        domain=[('type', '=', 'consu')]
    )

    item_code = fields.Char(string='Item Code')
    description = fields.Char(string='Description')
    uom = fields.Many2one('uom.uom', string='UOM')

    qty = fields.Float(string='QTY', default=1.0)
    in_progress_qty = fields.Float(string='In Progress QTY', default=0.0)

    price = fields.Float(string='Price', store=True)

    value = fields.Float(
        string='Value',
        compute='_compute_value',
        store=True
    )

    @api.depends('qty', 'price')
    def _compute_value(self):
        for record in self:
            record.value = (record.qty or 0.0) * (record.price or 0.0)

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.item_code = self.product_id.default_code
            self.description = self.product_id.name
            self.uom = self.product_id.uom_id
            self.price = self.product_id.lst_price  # FIXED

    @api.model
    def create(self, vals_list):
        """Handle creation with product defaults for batch creation."""
        # Handle both single dictionary and list of dictionaries
        if isinstance(vals_list, dict):
            vals_list = [vals_list]

        for vals in vals_list:
            if vals.get("product_id"):
                product = self.env['product.product'].browse(vals["product_id"])

                # Only set defaults if the fields are not already provided
                if "item_code" not in vals and product.default_code:
                    vals["item_code"] = product.default_code
                if "description" not in vals and product.name:
                    vals["description"] = product.name
                if "uom" not in vals and product.uom_id:
                    vals["uom"] = product.uom_id.id
                if "price" not in vals:
                    vals["price"] = product.lst_price

        return super().create(vals_list)

    def write(self, vals):
        """Handle product defaults when updating."""
        if vals.get("product_id"):
            product = self.env['product.product'].browse(vals["product_id"])

            # Only set defaults if the fields are not being explicitly set
            if "item_code" not in vals and product.default_code:
                vals["item_code"] = product.default_code
            if "description" not in vals and product.name:
                vals["description"] = product.name
            if "uom" not in vals and product.uom_id:
                vals["uom"] = product.uom_id.id
            if "price" not in vals:
                vals["price"] = product.lst_price

        return super().write(vals)
