"""Populate a fresh SUPPZONE database with the public storefront catalog."""

import base64
from pathlib import Path

from odoo import Command


ASSET_DIR = Path("/mnt/extra-addons/app_one/static/src/img")


def upsert_record(model_name, xml_id, values):
    record = env.ref(xml_id, raise_if_not_found=False)
    if record:
        record.sudo().write(values)
        return record.sudo()

    record = env[model_name].sudo().create(values)
    env["ir.model.data"].sudo().create(
        {
            "module": "app_one",
            "name": xml_id.split(".", 1)[1],
            "model": model_name,
            "res_id": record.id,
            "noupdate": True,
        }
    )
    return record


website = env.ref("base.default_website").sudo()
company = website.company_id
if env["sale.order"].sudo().search_count([("company_id", "=", company.id)]):
    raise RuntimeError("Catalog setup only runs on an empty database with no sales orders.")
if env["account.move"].sudo().search_count([("company_id", "=", company.id)]):
    raise RuntimeError("Catalog setup will not change currency after accounting entries exist.")

company.write({"name": "SUPPZONE"})
company.partner_id.write(
    {
        "email": "info@suppzone.com",
        "phone": "+20 100 458 8896",
        "street": "Nasr City near Alahly club",
        "city": "Cairo",
    }
)

currency = env["res.currency"].sudo().with_context(active_test=False).search(
    [("name", "=", "EGP")], limit=1
)
currency_values = {
    "name": "EGP",
    "symbol": "LE",
    "rounding": 0.01,
    "decimal_places": 2,
    "position": "after",
    "active": True,
}
if currency:
    currency.write(currency_values)
else:
    currency = env["res.currency"].sudo().create(currency_values)

if company.currency_id != currency:
    company.write({"currency_id": currency.id})

categories = {
    "creatine": env.ref("app_one.public_category_creatine").sudo(),
    "protein": env.ref("app_one.public_category_whey").sudo(),
    "pre_workout": env.ref("app_one.public_category_pre_workout").sudo(),
    "accessories": env.ref("app_one.public_category_shakers").sudo(),
    "gift_card": env.ref("app_one.public_category_gift_card").sudo(),
}

products = [
    {
        "xml_id": "app_one.suppzone_demo_product_creatine",
        "name": "Creatine Ganic",
        "default_code": "CREATINE-GANIC",
        "regular_price": 912.00,
        "sale_price": 820.80,
        "discount_percent": 10.0,
        "description": "Pure micronized creatine to support strength, power output, and muscle performance.",
        "category": "creatine",
        "image": "catalog-creatine-ganic.webp",
        "website_sequence": 10,
        "supplement_xml_id": "app_one.suppzone_demo_supplement_creatine",
        "supplement_category": "creatine",
    },
    {
        "xml_id": "app_one.suppzone_demo_product_whey",
        "name": "Whey Protein",
        "default_code": "WHEY-PROTEIN",
        "regular_price": 2451.00,
        "sale_price": 2205.90,
        "discount_percent": 10.0,
        "description": "A dual-protein formula delivering fast recovery and long-lasting muscle support with high protein and very low fat.",
        "category": "protein",
        "image": "catalog-whey-protein.webp",
        "website_sequence": 20,
        "supplement_xml_id": "app_one.suppzone_demo_supplement_whey",
        "supplement_category": "whey",
    },
    {
        "xml_id": "app_one.suppzone_demo_product_pre_workout",
        "name": "Pre-Workout",
        "default_code": "PRE-WORKOUT",
        "regular_price": 1368.00,
        "sale_price": 1368.00,
        "discount_percent": 0.0,
        "description": "A dual-protein formula delivering fast recovery and long-lasting muscle support with high protein and very low fat.",
        "category": "pre_workout",
        "image": "catalog-pre-workout.webp",
        "website_sequence": 30,
        "supplement_xml_id": "app_one.suppzone_demo_supplement_pre_workout",
        "supplement_category": "pre_workout",
    },
    {
        "xml_id": "app_one.suppzone_demo_product_shaker",
        "name": "Smart Shaker",
        "default_code": "SMART-SHAKER",
        "regular_price": 285.00,
        "sale_price": 285.00,
        "discount_percent": 0.0,
        "description": "A leak-proof 700ml shaker with a mixing ball for smooth protein shakes on the go.",
        "category": "accessories",
        "image": "catalog-smart-shaker.webp",
        "website_sequence": 40,
        "supplement_xml_id": "app_one.suppzone_demo_supplement_shaker",
        "supplement_category": "shaker",
    },
    {
        "xml_id": "app_one.suppzone_gift_card",
        "name": "Gift Card",
        "default_code": "GIFT-CARD",
        "regular_price": 2000.00,
        "sale_price": 2000.00,
        "discount_percent": 0.0,
        "description": "",
        "category": "gift_card",
        "image": "catalog-gift-card.webp",
        "website_sequence": 50,
        "supplement_xml_id": None,
        "supplement_category": None,
    },
]

related_product_codes = {
    "CREATINE-GANIC": ["WHEY-PROTEIN", "PRE-WORKOUT", "SMART-SHAKER"],
    "WHEY-PROTEIN": ["CREATINE-GANIC", "PRE-WORKOUT", "SMART-SHAKER"],
    "PRE-WORKOUT": ["CREATINE-GANIC", "WHEY-PROTEIN", "SMART-SHAKER"],
    "SMART-SHAKER": ["CREATINE-GANIC", "WHEY-PROTEIN", "PRE-WORKOUT"],
    "GIFT-CARD": ["CREATINE-GANIC", "WHEY-PROTEIN", "PRE-WORKOUT", "SMART-SHAKER"],
}

pricelist = upsert_record(
    "product.pricelist",
    "app_one.suppzone_online_pricelist",
    {
        "name": "SUPPZONE Online Prices",
        "currency_id": currency.id,
        "company_id": company.id,
        "website_id": website.id,
        "selectable": False,
        "sequence": 1,
    },
)

for item in products:
    image_path = ASSET_DIR / item["image"]
    image_content = base64.b64encode(image_path.read_bytes()).decode("ascii")
    product = upsert_record(
        "product.template",
        item["xml_id"],
        {
            "name": item["name"],
            "default_code": item["default_code"],
            "list_price": item["regular_price"],
            "description_sale": item["description"],
            "description_ecommerce": item["description"],
            "image_1920": image_content,
            "sale_ok": True,
            "is_published": True,
            "website_id": website.id,
            "website_sequence": item["website_sequence"],
            "public_categ_ids": [Command.set([categories[item["category"]].id])],
        },
    )
    product.write({"is_published": True})
    env["product.image"].sudo().search([("product_tmpl_id", "=", product.id)]).write(
        {"name": item["name"], "image_1920": image_content}
    )

    upsert_record(
        "product.pricelist.item",
        "app_one.suppzone_price_" + item["default_code"].lower().replace("-", "_"),
        {
            "pricelist_id": pricelist.id,
            "applied_on": "1_product",
            "product_tmpl_id": product.id,
            "base": "list_price",
            "compute_price": "discount" if item["discount_percent"] else "fixed",
            "fixed_price": item["sale_price"],
            "price_discount": item["discount_percent"],
            "min_quantity": 1,
        },
    )

    if item["supplement_xml_id"]:
        supplement = env.ref(item["supplement_xml_id"], raise_if_not_found=False)
        if supplement:
            supplement.sudo().write(
                {
                    "name": item["name"],
                    "description": item["description"],
                    "category": item["supplement_category"],
                    "price": item["sale_price"],
                    "stock_quantity": 0,
                    "available": False,
                    "state": "draft",
                    "website_product_id": False,
                }
            )

product_by_code = {
    item["default_code"]: env.ref(item["xml_id"]).sudo()
    for item in products
}
for default_code, related_codes in related_product_codes.items():
    product_by_code[default_code].write(
        {
            "alternative_product_ids": [
                Command.set([product_by_code[code].id for code in related_codes])
            ]
        }
    )

donation_product = env["product.template"].sudo().search(
    [("name", "=", "Donation"), ("website_id", "=", website.id)]
)
if donation_product:
    donation_product.write({"is_published": False})

review_partner_data = [
    (
        "suppzone_reference_reviewer_marwan",
        "Marwan",
        5.0,
        "Very Good Product, recommended.",
    ),
    (
        "suppzone_reference_reviewer_karem",
        "Kareem",
        4.0,
        "I like it , fantastic",
    ),
]
creatine = product_by_code["CREATINE-GANIC"]
for partner_xml_id, reviewer_name, rating_value, feedback in review_partner_data:
    reviewer = upsert_record(
        "res.partner",
        "app_one." + partner_xml_id,
        {"name": reviewer_name, "email": False},
    )
    review_xml_id = "app_one.suppzone_review_" + partner_xml_id.rsplit("_", 1)[1]
    review = env.ref(review_xml_id, raise_if_not_found=False)
    if not review:
        review = env["rating.rating"].sudo().search(
            [
                ("res_model", "=", "product.template"),
                ("res_id", "=", creatine.id),
                ("rating", "=", rating_value),
                ("feedback", "=", feedback),
            ],
            limit=1,
        )
    if not review:
        review = env["rating.rating"].sudo().create(
            {
                "res_model_id": env["ir.model"]._get_id("product.template"),
                "res_id": creatine.id,
                "partner_id": reviewer.id,
                "rating": rating_value,
                "feedback": feedback,
                "consumed": True,
            }
        )
    else:
        review.sudo().write(
            {
                "partner_id": reviewer.id,
                "rating": rating_value,
                "feedback": feedback,
                "consumed": True,
            }
        )

    old_message = review.message_id
    if old_message and old_message.message_type != "comment":
        review.sudo().write({"message_id": False})
        old_message.sudo().unlink()
    if not review.message_id:
        creatine.message_post(
            body=feedback,
            message_type="comment",
            author_id=reviewer.id,
            subtype_xmlid="mail.mt_comment",
            rating_id=review.id,
        )
    if not env.ref(review_xml_id, raise_if_not_found=False):
        env["ir.model.data"].sudo().create(
            {
                "module": "app_one",
                "name": review_xml_id.split(".", 1)[1],
                "model": "rating.rating",
                "res_id": review.id,
                "noupdate": True,
            }
        )

env.cr.commit()
print(
    "SUPPZONE catalog ready: 5 published products, live categories, EGP website prices, "
    "related products, and Creatine reviews."
)
