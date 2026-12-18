"""Verify checkout options before the isolated browser acceptance test."""

website = env.ref("base.default_website").sudo()
company = website.company_id
carrier_domain = [
    ("website_published", "=", True),
    ("company_id", "in", [False, company.id]),
    ("website_id", "in", [False, website.id]),
]
carriers = env["delivery.carrier"].sudo().search(carrier_domain)
carrier_prices = {carrier.name: carrier.fixed_price for carrier in carriers}
expected_carriers = {
    "Standard delivery": 57.0,
    "Pick up in store": 0.0,
}
for name, price in expected_carriers.items():
    carrier = carriers.filtered(lambda candidate: candidate.name == name)
    if (
        len(carrier) != 1
        or carrier_prices.get(name) != price
        or not carrier.allow_cash_on_delivery
    ):
        raise RuntimeError(f"Expected published carrier {name!r} at {price:.2f} LE.")

providers = env["payment.provider"].sudo().search(
    [
        ("active", "=", True),
        ("is_published", "=", True),
        ("company_id", "in", [False, company.id]),
        ("website_id", "in", [False, website.id]),
    ]
)
demo = providers.filtered(lambda provider: provider.code == "demo")
cash_on_delivery = providers.filtered(
    lambda provider: provider.code == "custom"
    and provider.custom_mode == "cash_on_delivery"
)
if len(demo) != 1 or demo.is_live:
    raise RuntimeError("Expected one published, non-live Demo provider.")
if len(cash_on_delivery) != 1:
    raise RuntimeError("Expected one published Cash on Delivery provider.")

print("Checkout verified: Standard delivery, Pick up in store, Demo, Cash on Delivery.")
