# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ExamScheduleWizard(models.TransientModel):
    _name = 'exam.schedule.wizard'
    _description = 'Exam Schedule Wizard'

    schedule_exam_date= fields.Datetime(string='Schedule Exam Date', required=True)
    intern_ids = fields.One2many('student.details', 'exam_wiz_id')

    @api.model
    def default_get(self, fields_list):
        res = super(ExamScheduleWizard, self).default_get(fields_list)
        active_id = self.env.context.get('active_id')
        internship_records = self.env['student.internship'].browse(self._context.get('active_ids', []))
        update_line = []
        for line in internship_records:
            if line.state not in ['enrolled']:
                raise ValidationError(_("You can only select the internship record which is in enrolled state."))
        for line in internship_records:
            update_line.append((0, 0, {
                'name': line.name,
                'full_name': line.full_name,
                'college_name': line.college_name,
                'contact_no': line.contact_no,
                'email': line.email,
                'course_name': line.course,
                'internship_session': line.internship_session,
                'schedule_exam_date': line.invite_date,
                'message': line.message,
                'intern_id': line.id,
                'state': line.state,
            }))
        res.update({'intern_ids': update_line,})
        return res

    def action_send_email(self):
        for record in self.intern_ids:
            record.intern_id.invite_date = self.schedule_exam_date
            body = f"""
                    <html>
                    <field name="body_html" type="html">
                    <table border="0" cellpadding="0" cellspacing="0" style="padding-top: 16px; background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tr><td align="center">
                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding: 16px; background-color: white; color: #454748; border-collapse:separate;">
                    <tbody>
                        <!-- HEADER -->
                        <tr>
                            <td align="center" style="min-width: 590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tr><td valign="middle">
                                    <span style="font-size: 12px;">BANCOM</span><br/>
                                    <span style="font-size: 12px;">Floor 12th, Tower-1, Artha Sez,</span><br/>
                                    <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/>
                                    <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Scheduled Exam for Bancom Internship Program</span>
                                </td><td valign="middle" align="right">
                                    <img src="https://bancom.io/web/image/711-ba907610/BANCOM-header-logo.png" style="padding: 0px; margin: 0px; height: auto; width: 80px;" t-att-alt="object.user_id.company_id.name"/>
                                </td></tr>
                                <tr><td colspan="2" style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,20`4,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin:16px 0px 16px 0px;"/>
                                </td></tr>
                            </table>
                        </td>
                    </tr>
                    <!-- CONTENT -->
                    <tr>
                        <td align="center" style="min-width: 590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tr><td valign="top" style="font-size: 13px;">
                                    <div>
                                        Dear {record.full_name},<br/>
                                        <p>Thank you for your interest in the BANCOM Internship Program. We have reviewed your application, and are excited to take the next step in our selection process.</p>
                                        <p>We are pleased to inform you that your exam has been scheduled as follows:</p>
                                        <p>Schedule Exam Date & Time: {record.schedule_exam_date}</p>
                                        <p>Location: Floor 12th, Tower-1, Artha Sez,<br/>Tech Zone 4, Near D-Mart,<br/>Greater Noida, UP</p>
                                        <p>Please Note: Arrive at least 15 minutes early and bring a valid ID. This exam will be the final step for your enrollment in the internship. For any query, feel free to reach out to us.</p>
                                        <p>We wish you all the best in your exam and look forward to seeing you soon!</p>
                                        <t t-out="object.wizard_id.welcome_message or ''">Warm Regards,<br>BANCOM Team <br> www.bancom.io</t>
                                    </div>
                                </td></tr>
                                <tr><td style="text-align:center;">
                                  <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;"/>
                                </td></tr>
                            </table>
                        </td>
                    </tr>
                    <!-- FOOTER -->
                    <tr>
                        <td align="center" style="min-width: 590px;">
                            <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                                <tr><td valign="middle" align="left">
                                    <t t-out="object.user_id.company_id.name or ''">BANCOM</t>
                                </td></tr>
                                <tr><td valign="middle" align="left" style="opacity: 0.7;">
                                    <t t-out="object.user_id.company_id.phone or ''">+91 (830) 6723-901</t>
                                    <t t-if="object.user_id.company_id.email">
                                        | <a t-attf-href="'mailto:%s' % {{ object.user_id.company_id.email }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.email or ''">upskills@bancom.io</a>
                                    </t>
                                    <t t-if="object.user_id.company_id.website">
                                        | <a t-attf-href="'%s' % {{ object.user_id.company_id.website }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.website or ''">https://bancom.io</a>
                                    </t>
                                </td></tr>
                            </table>
                        </td>
                    </tr>
                </tbody>
                </table>
                </td></tr>
                <!-- POWERED BY -->
                <tr><td align="center" style="min-width: 590px;">
                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
                      <tr><td style="text-align: center; font-size: 13px;">
                        Powered by <a target="_blank" href="https://bancom.io" style="color: #875A7B;">Bancom</a>
                      </td></tr>
                    </table>
                </td></tr>
                </table>
                            </field>
                            </html>
                            """
            email_admin = {
                        'subject': 'Scheduled Exam for Bancom Internship Program',
                        'body_html': body,
                        'email_to': record.email,
                        'email_cc': 'manisha@bancom.io',
                        'email_bcc':'manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                        'auto_delete': False,
                        'email_from': 'upskills@bancom.io',
                }
            mail_id = self.env['mail.mail'].sudo().create(email_admin)
            mail_id.sudo().send()
            record.intern_id.state = 'invited'


class ScheduleInternsExam(models.TransientModel):
    _name ="student.details"
    _description = 'Exam Schedule Wizard'

    name = fields.Char(string="#Reference No")
    full_name = fields.Char(string="Full Name")
    college_name = fields.Char(string="College Name")
    email = fields.Char(string="Email")
    course_name = fields.Char(string="Course Name")
    contact_no = fields.Char(string="Contact Number")
    internship_session = fields.Char(string="Type")
    schedule_exam_date = fields.Char(string="Schedule Exam Date")
    message = fields.Char(string="Message")
    exam_wiz_id = fields.Many2one('exam.schedule.wizard')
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