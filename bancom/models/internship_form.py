# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api, _
from odoo.addons.phone_validation.tools import phone_validation
from odoo.addons.website_crm.controllers import website_form
from urllib.parse import parse_qs
from odoo.http import request
import json
import random
import string
from odoo.exceptions import UserError

class Internship(models.Model):
      _name = "student.internship"
      _description = "Student Internship"
      _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
      _order = 'id desc'
      
      name = fields.Char(string="Name", tracking=True,)
      full_name = fields.Char(string="Full Name", tracking=True,)
      college_name = fields.Char(string="College Name", tracking=True,)
      address = fields.Char(string="address", tracking=True,)
      course = fields.Char(string="Course", tracking=True,)
      email = fields.Char(string="Email Id", tracking=True,)
      contact_no = fields.Char(string="Contact No", tracking=True,)
      message = fields.Text(string="Message", tracking=True,)
      payments_count = fields.Integer(compute="_compute_payments")
      partner_id = fields.Many2one('res.partner',string="Partner", tracking=True,)
      internship_session = fields.Selection([
            ('summer', 'Summer'),
            ('winter', 'Winter')
        ], string='Type', default='winter', tracking=True,)
      internship_pass = fields.Selection([
            ('basic', 'Basic'),
            ('premium', 'Premium')
        ], string='Intern Pass', tracking=True)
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
      invite_date = fields.Datetime(string='Invited Date', tracking=True,)
      joining_date = fields.Datetime(string='Joining Date', tracking=True,)
      college_internship = fields.Boolean(string="College Internship",)
      lead_created = fields.Boolean(string="Lead Created",)

      # • Enrolled
      # • Invited
      # • Show exam
      # • No show exam (Missed exam)
      # • Selected or Won
      # • Show Joining
      # • No show joining (Missed joining)

      def _send_exam_notification(self):
        if not self.invite_date:
          raise UserError(_('Please select the invitation date.'))
        if self.invite_date:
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

                                            <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Exam Schedule Details</span>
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
                                                Dear {self.full_name},<br/>
                                                <p>Thank you for your interest in the BANCOM Internship Program. We have reviewed your application, and are excited to take the next step in our selection process.</p>
                                                <p>We are pleased to inform you that your exam has been scheduled as follows:</p>
                                                <p>Schedule Exam Date & Time: {self.invite_date}</p>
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
          email_dict = {
                'subject': 'Scheduled Exam for Bancom Internship Program',
                'body_html': body,
                'email_to': self.email,
                'auto_delete': False,
                'email_from': 'upskills@bancom.io',
          }
          mail_id = self.env['mail.mail'].create(email_dict)
          mail_id.sudo().send()

      def send_invitation_email(self):
        self._send_exam_notification()
        self.write({'state': 'invited'})
        return True

      def appear_exam(self):
        self.write({'state': 'exam'})
        return True

      def missed_exam(self):
        self.write({'state': 'missed_exam'})
        return True

      def selected_in_exam(self):
        self.write({'state': 'selected'})
        return True

      def rejected_in_exam(self):
        self.write({'state': 'rejected'})
        return True

      def accept_joining(self):
        if not self.joining_date:
          raise UserError(_('Please select the joining date first.'))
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
                                    <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Welcome to BANCOM! Your Next Step Begins Now</span>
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
                                        <p>Dear {self.full_name}, </p>
                                        <p>Thank you for trusting us with your learning journey!</p>
                                        <p>We are pleased to onboard you to a bright and rewarding career journey with  us.
                                        Whether you are joining us for Internship Program or the Salesforce Training, we 
                                        cant wait to see the positive impact you will make at BANCOM.
                                        we are confirm that your joining date is {self.joining_date}.</p>
                                        <p>Congratulations and Welcome to BANCOM family!</p>
                                        <t t-out="object.wizard_id.welcome_message or ''">Warm Regards,<br>BANCOM Team <br> www.bancom.io</t>
                                    </div>
                                </td></tr>
                                <tr><td style="text-align:center;">
                                    <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;"/>
                                    </td>
                                </tr>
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
                    'subject': 'Welcome to BANCOM! Your Next Step Begins Now',
                    'body_html': body,
                    'email_to': self.email,
                    'email_cc': 'manisha@bancom.io',
                    'email_bcc':'manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
            }
        mail_id = self.env['mail.mail'].sudo().create(email_admin)
        mail_id.sudo().send()
        self.write({'state': 'joining'})
        return True

      def decline_joining(self):
        self.write({'state': 'missed_joining'})
        return True

      @api.model
      def create(self, vals):
        seq = self.env["ir.sequence"].next_by_code("student.internship")
        vals["name"] = seq
        return super().create(vals)

      def _compute_payments(self):
         for record in self:
            payment_records = self.env['account.payment'].search_count([('partner_id', '=', self.partner_id.id)])
            record.payments_count = payment_records   

      def action_view_payments(self):
          payments =self.env['account.payment'].search([('partner_id', '=', self.partner_id.id)])
          action = self.env.ref('account.action_account_payments').read()[0]
          action['domain'] = [('id', 'in', payments.ids)]
          return action      
