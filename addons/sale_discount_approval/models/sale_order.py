from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError

DEFAULT_LIMIT = 10.0


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    is_discount_approved = fields.Boolean(default=False, copy=False, tracking=True)
    discount_approved_by = fields.Many2one('res.users', readonly=True, copy=False)
    requires_discount_approval = fields.Boolean(
        compute='_compute_requires_discount_approval',
    )

    @api.model
    def _get_discount_approval_limit(self):
        param = self.env['ir.config_parameter'].sudo().get_param(
            'sale_discount_approval.limit'
        )
        try:
            return float(param) if param else DEFAULT_LIMIT
        except (TypeError, ValueError):
            return DEFAULT_LIMIT

    def _has_excess_discount(self):
        limit = self._get_discount_approval_limit()
        return any(line.discount > limit for line in self.order_line)

    @api.depends('order_line.discount')
    def _compute_requires_discount_approval(self):
        for order in self:
            order.requires_discount_approval = order._has_excess_discount()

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
            if order._has_excess_discount() and not order.is_discount_approved:
                raise UserError(_(
                    'This order has a discount greater than %s%% and must be '
                    'approved by a Sales Discount Approver before confirmation.',
                    order._get_discount_approval_limit(),
                ))
        return super().action_confirm()
