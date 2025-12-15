from odoo import models, fields

class OpBatch(models.Model):
    _inherit = "op.batch"

    classroom_ids = fields.One2many('op.classroom', 'batch_id', string='Classrooms')
