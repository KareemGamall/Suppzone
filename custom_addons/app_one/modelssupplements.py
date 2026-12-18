from odoo import models, fields


class Property(models.Model):
    _name = "property"
    _description = "Real Estate Property"

    name = fields.Char(string="Name", required=True)
    description = fields.Text(string="Description")
    postcode = fields.Char(string="Postcode")
    date_availability = fields.Date(string="Date Availability")
    expected_price = fields.Float(string="Selling Price")
    bedrooms = fields.Integer(string="Bedrooms")
    garage = fields.Boolean(string="Garage")
    garden = fields.Boolean(string="Garden")
