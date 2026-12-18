from pathlib import Path

from odoo import api, models
from odoo.modules.module import get_module_path
from odoo.orm.fields_binary import BinaryBytes
from odoo.tools.image import image_process


class Website(models.Model):
    _inherit = "website"

    @api.model
    def _ensure_suppzone_shop_categories(self):
        supplements = self.env.ref("app_one.suppzone_demo_category").sudo()
        categories = {
            "app_one.suppzone_demo_category": {
                "name": "Supplements",
                "parent_id": False,
                "website_published": True,
            },
            "app_one.public_category_creatine": {
                "name": "Creatine",
                "parent_id": supplements.id,
                "website_published": True,
            },
            "app_one.public_category_whey": {
                "name": "Protein",
                "parent_id": supplements.id,
                "website_published": True,
            },
            "app_one.public_category_pre_workout": {
                "name": "Pre-Workout",
                "parent_id": supplements.id,
                "website_published": True,
            },
            "app_one.public_category_shakers": {
                "name": "Accessories",
                "parent_id": False,
                "website_published": True,
            },
            "app_one.public_category_gift_card": {
                "name": "Gift Card",
                "parent_id": False,
                "website_published": False,
            },
        }
        for xml_id, values in categories.items():
            self.env.ref(xml_id).sudo().write(values)

    @api.model
    def _ensure_suppzone_categories_menu(self):
        website = self.env.ref("base.default_website").sudo()
        menu_model = self.env["website.menu"].sudo()
        menu_data = self.env["ir.model.data"].sudo()
        menu = self.env.ref("app_one.suppzone_categories_menu", raise_if_not_found=False)
        if not menu:
            menu = menu_model.search(
                [("website_id", "=", website.id), ("url", "=", "/categories")],
                limit=1,
            )

        values = {
            "name": "Categories",
            "url": "/categories",
            "parent_id": website.menu_id.id,
            "sequence": 15,
            "website_id": website.id,
        }
        if menu:
            menu.write(values)
        else:
            menu = menu_model.create(values)

        if not self.env.ref("app_one.suppzone_categories_menu", raise_if_not_found=False):
            menu_data.create(
                {
                    "module": "app_one",
                    "name": "suppzone_categories_menu",
                    "model": "website.menu",
                    "res_id": menu.id,
                    "noupdate": True,
                }
            )

    @api.model
    def _ensure_suppzone_wishlist_menu(self):
        website = self.env.ref("base.default_website").sudo()
        menu_model = self.env["website.menu"].sudo()
        menu_data = self.env["ir.model.data"].sudo()
        menu = self.env.ref("app_one.suppzone_wishlist_menu", raise_if_not_found=False)
        if not menu:
            menu = menu_model.search(
                [("website_id", "=", website.id), ("url", "=", "/shop/wishlist")],
                limit=1,
            )

        values = {
            "name": "Wishlist",
            "url": "/shop/wishlist",
            "parent_id": website.menu_id.id,
            "sequence": 17,
            "website_id": website.id,
        }
        if menu:
            menu.write(values)
        else:
            menu = menu_model.create(values)

        if not self.env.ref("app_one.suppzone_wishlist_menu", raise_if_not_found=False):
            menu_data.create(
                {
                    "module": "app_one",
                    "name": "suppzone_wishlist_menu",
                    "model": "website.menu",
                    "res_id": menu.id,
                    "noupdate": True,
                }
            )

    @api.model
    def _ensure_suppzone_product_reviews(self):
        review_view = self.env.ref(
            "website_sale.product_comment", raise_if_not_found=False
        )
        if review_view and not review_view.active:
            review_view.sudo().active = True

    @api.model
    def _apply_suppzone_branding(self):
        website = self.env.ref("base.default_website")
        assets = {
            "logo": ("static", "src", "img", "suppzone-logo.webp"),
            "favicon": ("static", "description", "icon.png"),
        }
        values = {}
        if website.name != "SUPPZONE":
            values["name"] = "SUPPZONE"

        module_path = Path(get_module_path("app_one"))
        for field_name, parts in assets.items():
            asset_path = module_path.joinpath(*parts)
            with asset_path.open("rb") as asset_file:
                asset_content = asset_file.read()
            asset = BinaryBytes(asset_content, filename=asset_path.name)
            if field_name == "favicon":
                expected_content = image_process(
                    asset,
                    size=(256, 256),
                    crop="center",
                    output_format="ICO",
                )
            else:
                expected_content = asset_content
            if bytes(getattr(website, field_name) or b"") != bytes(expected_content):
                values[field_name] = asset

        if values:
            website.write(values)
