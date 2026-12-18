"""Configure the SUPPZONE checkout methods using Odoo's built-in providers."""

website = env.ref("base.default_website").sudo()
company = website.company_id

standard_delivery = env.ref("delivery.free_delivery_carrier").sudo()

pickup_product_xmlid = "app_one.suppzone_pickup_delivery_product"
pickup_product = env.ref(pickup_product_xmlid, raise_if_not_found=False)
if not pickup_product:
    pickup_template = env["product.template"].sudo().search(
        [("default_code", "=", "SUPPZONE-PICKUP-DELIVERY")], limit=1
    )
    if not pickup_template:
        pickup_template = standard_delivery.product_id.product_tmpl_id.copy(
            {
                "name": "Pick up in store",
                "default_code": "SUPPZONE-PICKUP-DELIVERY",
                "list_price": 0.0,
                "sale_ok": False,
                "purchase_ok": False,
                "is_published": False,
            }
        )
    pickup_product = pickup_template.product_variant_id
    if not env["ir.model.data"].sudo().search(
        [("module", "=", "app_one"), ("name", "=", "suppzone_pickup_delivery_product")],
        limit=1,
    ):
        env["ir.model.data"].sudo().create(
            {
                "module": "app_one",
                "name": "suppzone_pickup_delivery_product",
                "model": "product.product",
                "res_id": pickup_product.id,
                "noupdate": True,
            }
        )
pickup_product.product_tmpl_id.sudo().write(
    {
        "name": "Pick up in store",
        "default_code": "SUPPZONE-PICKUP-DELIVERY",
        "list_price": 0.0,
        "sale_ok": False,
        "purchase_ok": False,
        "is_published": False,
    }
)

standard_delivery.write(
    {
        "name": "Standard delivery",
        "delivery_type": "fixed",
        "sequence": 1,
        "website_published": True,
    }
)
standard_delivery.write({"fixed_price": 57.0})
standard_delivery.write({"allow_cash_on_delivery": True})

pickup_xmlid = "app_one.suppzone_pickup_carrier"
pickup = env.ref(pickup_xmlid, raise_if_not_found=False)
if not pickup:
    pickup = env["delivery.carrier"].sudo().search(
        [
            ("name", "=", "Pick up in store"),
            ("delivery_type", "=", "fixed"),
            ("website_published", "=", True),
            ("company_id", "in", [False, company.id]),
            ("website_id", "in", [False, website.id]),
        ],
        limit=1,
    )
if not pickup:
    pickup = env["delivery.carrier"].sudo().create(
        {
            "name": "Pick up in store",
            "delivery_type": "fixed",
            "fixed_price": 0.0,
            "sequence": 2,
            "product_id": pickup_product.id,
            "website_published": True,
        }
    )
    env["ir.model.data"].sudo().create(
        {
            "module": "app_one",
            "name": "suppzone_pickup_carrier",
            "model": "delivery.carrier",
            "res_id": pickup.id,
            "noupdate": True,
        }
    )
else:
    pickup.sudo().write(
        {
            "name": "Pick up in store",
            "delivery_type": "fixed",
            "sequence": 2,
            "product_id": pickup_product.id,
            "website_published": True,
        }
    )
    pickup.sudo().write({"fixed_price": 0.0})
    if not env["ir.model.data"].sudo().search(
        [("module", "=", "app_one"), ("name", "=", "suppzone_pickup_carrier")],
        limit=1,
    ):
        env["ir.model.data"].sudo().create(
            {
                "module": "app_one",
                "name": "suppzone_pickup_carrier",
                "model": "delivery.carrier",
                "res_id": pickup.id,
                "noupdate": True,
            }
        )

pickup.sudo().write({"allow_cash_on_delivery": True})

demo_provider = env["payment.provider"].sudo().search(
    [("code", "=", "demo"), ("company_id", "=", company.id)], limit=1
)
if not demo_provider:
    raise RuntimeError(
        "Odoo's Demo provider is missing. Install app_one so its payment_demo dependency is installed."
    )
demo_provider.write(
    {
        "name": "Demo",
        "active": True,
        "is_live": False,
        "is_published": True,
        "sequence": 10,
    }
)

cash_on_delivery = env.ref("delivery.payment_provider_cod").sudo()
if cash_on_delivery.custom_mode != "cash_on_delivery":
    raise RuntimeError("The built-in Cash on Delivery provider has an unexpected mode.")
cash_on_delivery.write(
    {
        "name": "Cash on Delivery",
        "active": True,
        "is_live": True,
        "is_published": True,
        "sequence": 20,
    }
)

env.cr.commit()
print(
    "SUPPZONE checkout ready: Standard delivery (57 LE), Pick up in store (free), "
    "Demo (test mode), and Cash on Delivery."
)
