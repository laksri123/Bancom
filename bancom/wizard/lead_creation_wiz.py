# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class LeadCreationWizard(models.TransientModel):
    _name = 'lead.creation.wizard'
    _description = 'Lead Creation Wizard'

    intern_ids = fields.One2many('lead.details', 'lead_wiz_id')

    @api.model
    def default_get(self, fields_list):
        res = super(LeadCreationWizard, self).default_get(fields_list)
        active_id = self.env.context.get('active_id')
        internship_records = self.env['student.internship'].browse(self._context.get('active_ids', []))
        update_line = []
        for line in internship_records:
            if not line.lead_created:
                update_line.append((0, 0, {
                    'name': line.name,
                    'full_name': line.full_name,
                    'college_name': line.college_name,
                    'contact_no': line.contact_no,
                    'email': line.email,
                    'course_name': line.course,
                    'internship_session': line.internship_session,
                    'message': line.message,
                    'intern_id': line.id,
                    'state': line.state,
                }))
        res.update({'intern_ids': update_line,})
        return res

    def action_create_lead(self):
        crm_lead_ob = self.env['crm.lead']
        for record in self.intern_ids:
            if not record.intern_id.lead_created:
                spl = record.full_name.split()
                if len(spl) >= 2:
                    dic = {
                            'name': str(record.name) + ' - ' + str(record.full_name),
                            'internship': record.name,
                            'full_name': record.full_name,
                            'college_name': record.college_name,
                            'phone': record.contact_no,
                            'course': record.course_name,
                            'email_from': record.email,
                            'type_session': record.internship_session,
                            'internship_id': record.intern_id.id,
                            'type': 'opportunity',
                            'description': record.message,
                            'form_type': 'internship',
                            'first_name': spl[0],
                            'last_name': spl[1],
                    }
                elif len(spl) == 1:
                    dic = {
                            'name': str(record.name) + ' - ' + str(record.full_name),
                            'internship': record.name,
                            'full_name': record.full_name,
                            'college_name': record.college_name,
                            'phone': record.contact_no,
                            'course': record.course_name,
                            'email_from': record.email,
                            'type_session': record.internship_session,
                            'internship_id': record.intern_id.id,
                            'type': 'opportunity',
                            'description': record.message,
                            'form_type': 'internship',
                            'first_name': spl[0],
                    }
                else:
                    dic = {
                            'name': str(record.name) + ' - ' + str(record.full_name),
                            'internship': record.name,
                            'full_name': record.full_name,
                            'college_name': record.college_name,
                            'phone': record.contact_no,
                            'course': record.course_name,
                            'email_from': record.email,
                            'type_session': record.internship_session,
                            'internship_id': record.intern_id.id,
                            'type': 'opportunity',
                            'description': record.message,
                            'form_type': 'internship',
                    }
                opportunity = crm_lead_ob.create(dic)
                record.intern_id.lead_created = True


class Lead_Details(models.TransientModel):
    _name = "lead.details"
    _description = 'Lead_Details Wizard'

    name = fields.Char(string="#Reference No")
    full_name = fields.Char(string="Full Name")
    college_name = fields.Char(string="College Name")
    email = fields.Char(string="Email")
    course_name = fields.Char(string="Course Name")
    contact_no = fields.Char(string="Contact Number")
    internship_session = fields.Selection([
            ('summer', 'Summer'),
            ('winter', 'Winter')
        ], string='Type',)
    message = fields.Char(string="Message")
    lead_wiz_id = fields.Many2one('lead.creation.wizard')
    intern_id = fields.Many2one('student.internship', string="Internship Record")
    state = fields.Selection([
            ('enrolled', 'Enrolled'),
            ('invited', 'Invited'),
            ('exam', 'Appear In Exam'),
            ('missed_exam', 'Missed Exam'),
            ('selected', 'Selected'),
            ('rejected', 'Rejected'),
            ('joining', 'Joining'),
            ('missed_joining', 'Missed Joining'),
        ], string='State', default='enrolled', tracking=True,)