"""Create one clearly labeled, repeatable abandoned-cart dashboard fixture."""

from datetime import datetime, timedelta

from odoo import Command, fields


partner_xmlid = "app_one.suppzone_dashboard_test_partner"
cart_xmlid = "app_one.suppzone_dashboard_test_cart"
partner = env.ref(partner_xmlid, raise_if_not_found=False)
if partner:
    if partner.email != "suppzone-dashboard-test@example.invalid":
        raise RuntimeError("The dashboard fixture partner XML ID points to unexpected data.")
else:
    partner = env["res.partner"].create(
        {
            "name": "SUPPZONE Dashboard Test Cart",
            "email": "suppzone-dashboard-test@example.invalid",
        }
    )
    env["ir.model.data"].create(
        {
            "module": "app_one",
            "name": partner_xmlid.split(".", 1)[1],
            "model": "res.partner",
            "res_id": partner.id,
            "noupdate": True,
        }
    )

website = env.ref("base.default_website")
product = env.ref("app_one.suppzone_demo_product_whey")
cart = env.ref(cart_xmlid, raise_if_not_found=False)
if cart and cart.state != "draft":
    raise RuntimeError("The existing dashboard fixture order is no longer a draft cart.")
abandoned_delay = website.cart_abandoned_delay or 1.0
fixture_age_hours = abandoned_delay + 1.0

values = {
    "partner_id": partner.id,
    "partner_invoice_id": partner.id,
    "partner_shipping_id": partner.id,
    "website_id": website.id,
    "date_order": fields.Datetime.to_string(
        datetime.utcnow() - timedelta(hours=fixture_age_hours)
    ),
    "order_line": [
        Command.clear(),
        Command.create(
            {
                "product_id": product.product_variant_id.id,
                "product_uom_qty": 2,
            }
        ),
    ],
}
if cart:
    cart.write(values)
else:
    cart = env["sale.order"].create(values)
    env["ir.model.data"].create(
        {
            "module": "app_one",
            "name": cart_xmlid.split(".", 1)[1],
            "model": "sale.order",
            "res_id": cart.id,
            "noupdate": True,
        }
    )

if not cart.is_abandoned_cart:
    raise RuntimeError("Odoo did not classify the dashboard fixture as an abandoned cart.")

metrics = env["supplement"].get_dashboard_metrics()
if metrics["abandoned_cart_count"] < 1:
    raise RuntimeError("The dashboard metric did not include the test cart.")

env.cr.commit()
print(
    "Dashboard test cart ready: "
    f"{cart.name} is an open two-unit Whey cart older than the configured delay."
)
