from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    is_discount_approved = fields.Boolean(default=False, copy=False, tracking=True)
    discount_approved_by = fields.Many2one('res.users', readonly=True, copy=False)
    requires_discount_approval = fields.Boolean(
        compute='_compute_requires_discount_approval',
    )

    @api.depends('order_line.discount')
    def _compute_requires_discount_approval(self):
        for order in self:
            order.requires_discount_approval = any(
                line.discount > 10.0 for line in order.order_line
            )

    def action_approve_discount(self):
        if not self.env.user.has_group(
            'sale_discount_approval.group_sales_discount_approver'
        ):
            raise AccessError(
                _('Only Sales Discount Approvers can approve discounts.')
            )
        self.write({
            'is_discount_approved': True,
            'discount_approved_by': self.env.user.id,
        })
        return True

    def action_confirm(self):
        for order in self:
            if order.requires_discount_approval and not order.is_discount_approved:
                raise UserError(_(
                    'This order has a discount greater than 10% and must be '
                    'approved by a Sales Discount Approver before confirmation.'
                ))
        return super().action_confirm()
