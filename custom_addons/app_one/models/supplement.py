from odoo import models, fields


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
