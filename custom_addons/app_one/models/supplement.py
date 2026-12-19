from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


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

    _WORKFLOW_TRANSITIONS = {
        "draft": {"in_stock"},
        "in_stock": {"draft", "sold_out"},
        "sold_out": {"draft", "in_stock"},
    }

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("state", "draft") != "draft":
                raise UserError("New supplement records must start in Draft.")
        supplements = super().create(vals_list)
        supplements._sync_shop_publication()
        return supplements

    def write(self, vals):
        if "website_product_id" in vals:
            requested_product_id = vals["website_product_id"] or False
            for supplement in self:
                if (
                    supplement.state == "in_stock"
                    and requested_product_id != supplement.website_product_id.id
                    and vals.get("state") != "draft"
                ):
                    raise UserError(
                        "Return this supplement to Draft before changing its shop product."
                    )

        if "state" in vals:
            target_state = vals["state"]
            for supplement in self:
                if target_state == supplement.state:
                    continue
                allowed_states = self._WORKFLOW_TRANSITIONS.get(supplement.state, set())
                if target_state not in allowed_states:
                    raise UserError(
                        "Invalid supplement workflow transition from %s to %s."
                        % (supplement.state, target_state)
                    )

                quantity = vals.get("stock_quantity", supplement.stock_quantity)
                available = vals.get("available", supplement.available)
                product_id = vals.get(
                    "website_product_id", supplement.website_product_id.id
                )
                if target_state == "in_stock":
                    if quantity <= 0:
                        raise UserError("Add a positive stock quantity before selling.")
                    if not available:
                        raise UserError("Enable Available before putting this item in stock.")
                    if not product_id:
                        raise UserError("Link a shop product before putting this item in stock.")
                    product = self.env["product.template"].browse(product_id).exists()
                    if not product or not product.sale_ok or not product.active:
                        raise UserError("Choose an active shop product that can be sold.")
                elif target_state == "sold_out":
                    if quantity != 0 or available:
                        raise UserError(
                            "A sold-out item must have zero stock and be unavailable."
                        )
                elif target_state == "draft" and available:
                    raise UserError("Disable Available before returning this item to Draft.")

        previously_linked_products = self.mapped("website_product_id")
        result = super().write(vals)

        exhausted = self.filtered(
            lambda supplement: supplement.state == "in_stock"
            and supplement.stock_quantity == 0
        )
        if exhausted:
            super(Supplement, exhausted).write(
                {"state": "sold_out", "available": False}
            )

        self._sync_shop_publication(previously_linked_products)
        return result

    @api.constrains("stock_quantity")
    def _check_non_negative_stock(self):
        if any(supplement.stock_quantity < 0 for supplement in self):
            raise ValidationError("Stock quantity cannot be negative.")

    def action_put_in_stock(self):
        for supplement in self:
            if supplement.state != "draft":
                raise UserError("Only Draft supplements can be put in stock.")
        self.write({"state": "in_stock"})
        return True

    def action_mark_sold_out(self):
        for supplement in self:
            if supplement.state != "in_stock":
                raise UserError("Only In Stock supplements can be marked sold out.")
        self.write(
            {"state": "sold_out", "stock_quantity": 0, "available": False}
        )
        return True

    def action_restock(self):
        for supplement in self:
            if supplement.state != "sold_out":
                raise UserError("Only Sold Out supplements can be restocked.")
        self.write({"state": "in_stock", "available": True})
        return True

    def action_return_to_draft(self):
        for supplement in self:
            if supplement.state == "draft":
                raise UserError("This supplement is already in Draft.")
        self.write({"state": "draft", "available": False})
        return True

    def _sync_shop_publication(self, previously_linked_products=None):
        """Publish linked shop items only while stock is saleable."""
        products = self.mapped("website_product_id")
        if previously_linked_products:
            products |= previously_linked_products

        for product in products:
            should_publish = bool(
                self.search_count(
                    [
                        ("website_product_id", "=", product.id),
                        ("available", "=", True),
                        ("stock_quantity", ">", 0),
                        ("state", "=", "in_stock"),
                    ]
                )
            )
            if product.is_published != should_publish:
                product.write({"is_published": should_publish})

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
