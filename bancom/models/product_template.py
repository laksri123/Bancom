from odoo import api, Command, fields, models

class ProductTemplate(models.Model):
    _inherit = "product.template"

    training_product = fields.Boolean(string="Training Period")
    