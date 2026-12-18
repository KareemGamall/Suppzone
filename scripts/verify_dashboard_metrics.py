"""Assert that the dashboard reads the isolated checkout and cart fixtures."""

from pathlib import Path


module = env["ir.module.module"].search([("name", "=", "app_one")], limit=1)
if not module or module.state != "installed":
    raise AssertionError("Install app_one before checking its dashboard metrics.")

website = env.ref("base.default_website")
if website.name != "SUPPZONE":
    raise AssertionError("The default website is missing SUPPZONE branding.")
module_path = Path("/mnt/extra-addons/app_one")
if bytes(website.logo) != (module_path / "static/src/img/suppzone-logo.webp").read_bytes():
    raise AssertionError("The website logo does not match the packaged SUPPZONE logo.")
if not bytes(website.favicon):
    raise AssertionError("The website favicon is empty.")

products = [
    env.ref("app_one.suppzone_demo_product_creatine"),
    env.ref("app_one.suppzone_demo_product_whey"),
    env.ref("app_one.suppzone_demo_product_pre_workout"),
    env.ref("app_one.suppzone_demo_product_shaker"),
]
if any(not product.is_published or not product.image_1920 for product in products):
    raise AssertionError("One or more SUPPZONE catalog products are unpublished or missing an image.")

order = env["sale.order"].search(
    [
        ("transaction_ids.provider_id.code", "=", "demo"),
        ("transaction_ids.state", "=", "done"),
        ("state", "in", ["sale", "done"]),
    ],
    order="id desc",
    limit=1,
)
expected_carriers = {
    env.ref("delivery.free_delivery_carrier").id,
    env.ref("app_one.suppzone_pickup_carrier").id,
}
if not order or order.carrier_id.id not in expected_carriers:
    raise AssertionError(
        "A successful Demo order with Standard delivery or Pick up in store was not found."
    )

cart = env.ref("app_one.suppzone_dashboard_test_cart", raise_if_not_found=False)
if not cart or not cart.is_abandoned_cart:
    raise AssertionError("Run prepare_dashboard_test_cart.py before checking abandoned carts.")

metrics = env["supplement"].get_dashboard_metrics()
top_products = metrics["top_products"]
abandoned_cart_count = metrics["abandoned_cart_count"]

if metrics["supplement_count"] < 4:
    raise AssertionError("The four supplement records are missing.")
if not top_products or not any("Whey Protein" in item["name"] for item in top_products):
    raise AssertionError("The confirmed Demo order is missing from top-selling products.")
if abandoned_cart_count < 1:
    raise AssertionError("The dashboard metric did not count the abandoned-cart fixture.")

print(
    "Phase 2 fixtures verified: "
    f"supplements={metrics['supplement_count']}, "
    f"top_products={top_products}, "
    f"abandoned_cart_count={abandoned_cart_count}, "
    f"demo_order={order.name}, demo_state={order.state}, "
    f"delivery={order.carrier_id.name}, website={website.name}."
)
