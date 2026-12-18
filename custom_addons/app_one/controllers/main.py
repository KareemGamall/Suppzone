from odoo import http
from odoo.http import request


class SuppzoneWebsiteController(http.Controller):
    @http.route("/categories", type="http", auth="public", website=True, sitemap=True)
    def categories(self, **kwargs):
        return request.render("app_one.suppzone_categories_page")
