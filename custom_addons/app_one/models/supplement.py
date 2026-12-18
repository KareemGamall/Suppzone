from odoo import api, fields, models


class Supplement(models.Model):
    _name = "supplement"
    _description = "Gym Supplements"
    _rec_name = "name"
    _order = "name"

    name = fields.Char(string="Product Name", required=True)
    description = fields.Text(string="Description")
    category = fields.Selection([
        ('creatine', 'Creatine'),
        ('shaker', 'Shaker'),
        ('pre_workout', 'Pre-Workout'),
        ('whey', 'Whey Protein'),
    ], string="Category")

    website_product_id = fields.Many2one(
        "product.template",
        string="Shop Product",
        domain=[("sale_ok", "=", True)],
        ondelete="set null",
        help="The published shop product controlled by this supplement's availability and stock.",
    )

    price = fields.Float(string="Price")
    stock_quantity = fields.Integer(string="Stock Quantity")
    available = fields.Boolean(string="Available", default=True)
    date_added = fields.Date(
        string="Date Added",
        default=fields.Date.today
    )    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_stock', 'In Stock'),
        ('sold_out', 'Sold Out'),
    ], default='draft')

    @api.model_create_multi
    def create(self, vals_list):
        supplements = super().create(vals_list)
        supplements._sync_shop_publication()
        return supplements

    def write(self, vals):
        result = super().write(vals)
        self._sync_shop_publication()
        return result

    def _sync_shop_publication(self):
        """Publish linked shop items only while stock is saleable."""
        for supplement in self.filtered("website_product_id"):
            should_publish = bool(
                supplement.available
                and supplement.stock_quantity > 0
                and supplement.state == "in_stock"
            )
            if supplement.website_product_id.is_published != should_publish:
                supplement.website_product_id.write({"is_published": should_publish})

    @api.model
    def get_dashboard_metrics(self):
        """Return order-backed metrics visible to the current internal user."""
        self.check_access("read")
        SaleOrder = self.env["sale.order"]
        SaleOrderLine = self.env["sale.order.line"]
        SaleOrder.check_access("read")
        SaleOrderLine.check_access("read")

        top_selling = SaleOrderLine._read_group(
            [
                ("order_id.state", "in", ["sale", "done"]),
                ("product_id", "!=", False),
                ("is_delivery", "=", False),
            ],
            ["product_id"],
            ["product_uom_qty:sum"],
            limit=5,
            order="product_uom_qty:sum desc",
        )
        top_products = [
            {"name": product.display_name, "units": int(quantity or 0)}
            for product, quantity in top_selling
        ]

        abandoned_cart_count = SaleOrder.search_count(
            [("is_abandoned_cart", "=", True)]
        )
        return {
            "supplement_count": self.search_count([]),
            "top_products": top_products,
            "abandoned_cart_count": abandoned_cart_count,
        }
