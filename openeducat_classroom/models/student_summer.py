from odoo import models, fields

class OpBatch(models.Model):
    _inherit = "op.student"

    classroom_id = fields.Many2one(
        'op.classroom',
        string='Classroom'
    )
