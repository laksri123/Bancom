# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api

class JoiningWizard(models.TransientModel):
    _name = 'joining.email.wizard'
    _description = 'Joining Email Wizard'

    joining_date = fields.Datetime(string='Joining Date', required=True)
    joining_intern_ids = fields.One2many('intern.details', 'exam_wiz_id')

    @api.model
    def default_get(self, fields_list):
        res = super(JoiningWizard, self).default_get(fields_list)
        internship_records = self.env['student.internship'].browse(self._context.get('active_ids', []))
        update_line = []
        for line in internship_records:
            print("line*****", line)
            update_line.append((0, 0, {
                'name': line.name,
                'full_name': line.full_name,
                'college_name': line.college_name,
                'contact_no': line.contact_no,
                'email': line.email,
                'course_name': line.course,
                'internship_session': line.internship_session,
                'joining_date': line.joining_date,
                'message': line.message,
                'intern_id': line.id
            }))
        res.update({'joining_intern_ids': update_line})
        return res

    def action_send_email(self):
        for record in self.joining_intern_ids:
            print("record****",record)
            record.intern_id.joining_date = self.joining_date
            

class InternsDetails(models.TransientModel):
    _name = "intern.details"
    _description = 'Exam Schedule Wizard'

    name = fields.Char(string="#Reference No")
    full_name = fields.Char(string="Full Name")
    college_name = fields.Char(string="College Name")
    email = fields.Char(string="Email")
    course_name = fields.Char(string="Course Name")
    contact_no = fields.Char(string="Contact Number")
    internship_session = fields.Char(string="Type")
    joining_date = fields.Datetime(string="Joining Date")
    message = fields.Char(string="Message")
    intern_id = fields.Many2one('student.internship', string="Internship Record")
    exam_wiz_id = fields.Many2one('joining.email.wizard')
