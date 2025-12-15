from odoo import api, fields, models


class StudyConfirmation(models.Model):
    _name = 'student.study.confirmation'

    student_id = fields.Many2one('res.users')
    attendance_id = fields.Many2one('hr.attendance')
    confirmation_time = fields.Datetime(string="Confirmed At")
    duration = fields.Float(default=2.0)  # hours confirmed
