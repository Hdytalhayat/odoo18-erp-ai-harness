from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase


class TestSaleDiscountApproval(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Test Customer'})
        cls.product = cls.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
            'sale_ok': True,
        })
        approver_group = cls.env.ref(
            'sale_discount_approval.group_sales_discount_approver'
        )
        salesman_group = cls.env.ref('sales_team.group_sale_salesman')
        cls.approver = cls.env['res.users'].create({
            'name': 'Discount Approver',
            'login': 'discount_approver_test',
            'groups_id': [(6, 0, [approver_group.id])],
        })
        cls.regular_user = cls.env['res.users'].create({
            'name': 'Regular Sales User',
            'login': 'discount_regular_test',
            'groups_id': [(6, 0, [salesman_group.id])],
        })

    def _create_order(self, discount):
        return self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [(0, 0, {
                'product_id': self.product.id,
                'product_uom_qty': 1.0,
                'price_unit': 100.0,
                'discount': discount,
            })],
        })

    def test_discount_at_limit_confirms_without_approval(self):
        order = self._create_order(10.0)
        self.assertFalse(order.requires_discount_approval)
        order.action_confirm()
        self.assertEqual(order.state, 'sale')
        self.assertFalse(order.is_discount_approved)

    def test_discount_above_limit_blocks_confirmation(self):
        order = self._create_order(15.0)
        self.assertTrue(order.requires_discount_approval)
        with self.assertRaises(UserError):
            order.action_confirm()
        self.assertEqual(order.state, 'draft')

    def test_only_approver_can_approve_and_then_confirm(self):
        order = self._create_order(20.0)
        with self.assertRaises(AccessError):
            order.with_user(self.regular_user).action_approve_discount()
        self.assertFalse(order.is_discount_approved)

        order.with_user(self.approver).action_approve_discount()
        order.invalidate_recordset()
        self.assertTrue(order.is_discount_approved)
        self.assertEqual(order.discount_approved_by, self.approver)

        order.with_user(self.approver).action_confirm()
        self.assertEqual(order.state, 'sale')

    def test_custom_limit_changes_approval_threshold(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'sale_discount_approval.limit', '20.0'
        )

        below_limit = self._create_order(15.0)
        self.assertFalse(below_limit.requires_discount_approval)
        below_limit.action_confirm()
        self.assertEqual(below_limit.state, 'sale')

        above_limit = self._create_order(25.0)
        self.assertTrue(above_limit.requires_discount_approval)
        with self.assertRaises(UserError) as error:
            above_limit.action_confirm()
        self.assertIn('20', str(error.exception))
        self.assertEqual(above_limit.state, 'draft')

    def test_report_shows_approval_reference(self):
        # Avoid wkhtmltopdf fetching assets over HTTP in isolated test containers.
        self.env['ir.config_parameter'].sudo().set_param('web.base.url', '')
        approved_order = self._create_order(20.0)
        approved_order.with_user(self.approver).action_approve_discount()
        self.env.flush_all()

        report = self.env['ir.actions.report'].with_context(
            force_report_rendering=True
        )
        pdf = report._render_qweb_pdf(
            'sale.action_report_saleorder', [approved_order.id]
        )[0]
        self.assertTrue(pdf.startswith(b'%PDF'))

        html = self.env['ir.actions.report']._render_qweb_html(
            'sale.action_report_saleorder', [approved_order.id]
        )[0]
        if isinstance(html, bytes):
            html = html.decode()
        self.assertIn('Discount Approved By', html)
        self.assertIn(self.approver.name, html)

        plain_order = self._create_order(5.0)
        plain_html = self.env['ir.actions.report']._render_qweb_html(
            'sale.action_report_saleorder', [plain_order.id]
        )[0]
        if isinstance(plain_html, bytes):
            plain_html = plain_html.decode()
        self.assertNotIn('Discount Approved By', plain_html)
        self.assertNotIn(self.approver.name, plain_html)
