from odoo import api, Command, fields, models

class ProductTemplate(models.Model):
    _inherit = "product.template"

    training_product = fields.Boolean(string="Is Training Product")

class AccountMove(models.Model):
    _inherit = "account.move"

    course = fields.Char(string="Course")
    