from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import TransactionCase


class TestSupplementWorkflow(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env["product.template"].create(
            {
                "name": "Workflow Test Product",
                "sale_ok": True,
                "is_published": True,
            }
        )

    def _create_supplement(self, **values):
        vals = {
            "name": "Workflow Test Supplement",
            "category": "creatine",
            "website_product_id": self.product.id,
            "stock_quantity": 5,
            "available": True,
        }
        vals.update(values)
        return self.env["supplement"].create(vals)

    def test_new_supplements_start_in_draft(self):
        supplement = self._create_supplement()
        self.assertEqual(supplement.state, "draft")
        self.assertFalse(self.product.is_published)

    def test_put_in_stock_requires_stock_availability_and_product(self):
        no_stock = self._create_supplement(stock_quantity=0)
        with self.assertRaises(UserError):
            no_stock.action_put_in_stock()

        unavailable = self._create_supplement(available=False)
        with self.assertRaises(UserError):
            unavailable.action_put_in_stock()

        unlinked = self._create_supplement(website_product_id=False)
        with self.assertRaises(UserError):
            unlinked.action_put_in_stock()

        non_saleable_product = self.env["product.template"].create(
            {"name": "Internal Product", "sale_ok": False}
        )
        non_saleable = self._create_supplement(
            website_product_id=non_saleable_product.id
        )
        with self.assertRaises(UserError):
            non_saleable.action_put_in_stock()

    def test_workflow_controls_publication_and_restocking(self):
        supplement = self._create_supplement()

        supplement.action_put_in_stock()
        self.assertEqual(supplement.state, "in_stock")
        self.assertTrue(self.product.is_published)

        supplement.action_mark_sold_out()
        self.assertEqual(supplement.state, "sold_out")
        self.assertEqual(supplement.stock_quantity, 0)
        self.assertFalse(supplement.available)
        self.assertFalse(self.product.is_published)

        with self.assertRaises(UserError):
            supplement.action_restock()

        supplement.write({"stock_quantity": 3})
        self.assertEqual(supplement.state, "sold_out")
        self.assertFalse(self.product.is_published)

        supplement.action_restock()
        self.assertEqual(supplement.state, "in_stock")
        self.assertTrue(supplement.available)
        self.assertTrue(self.product.is_published)

    def test_zero_stock_automatically_marks_item_sold_out(self):
        supplement = self._create_supplement()
        supplement.action_put_in_stock()

        supplement.write({"stock_quantity": 0})

        self.assertEqual(supplement.state, "sold_out")
        self.assertFalse(supplement.available)
        self.assertFalse(self.product.is_published)

    def test_invalid_state_jumps_and_negative_stock_are_rejected(self):
        supplement = self._create_supplement()

        with self.assertRaises(UserError):
            supplement.write({"state": "sold_out"})
        with self.assertRaises(UserError):
            self.env["supplement"].create(
                {"name": "Premature Stock", "state": "in_stock"}
            )
        with self.assertRaises(ValidationError):
            supplement.write({"stock_quantity": -1})

    def test_shop_product_cannot_be_unlinked_while_in_stock(self):
        supplement = self._create_supplement()
        supplement.action_put_in_stock()

        with self.assertRaises(UserError):
            supplement.write({"website_product_id": False})

        supplement.action_return_to_draft()
        supplement.write({"website_product_id": False})
        self.assertFalse(self.product.is_published)

    def test_return_to_draft_unpublishes_product(self):
        supplement = self._create_supplement()
        supplement.action_put_in_stock()

        supplement.action_return_to_draft()

        self.assertEqual(supplement.state, "draft")
        self.assertFalse(supplement.available)
        self.assertFalse(self.product.is_published)
