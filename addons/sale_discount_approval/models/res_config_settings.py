from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sale_discount_approval_limit = fields.Float(
        string='Discount Approval Limit (%)',
        config_parameter='sale_discount_approval.limit',
        default=10.0,
    )
