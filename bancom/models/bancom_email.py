# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api
from datetime import datetime
from odoo.exceptions import ValidationError, UserError
from werkzeug import urls
from odoo.addons.payment import utils as payment_utils

    
class CrmEmail(models.Model):
    _inherit = 'crm.lead'


    first_name = fields.Char(string="First Name")
    last_name = fields.Char(string="Last Name")
    yop_secondry = fields.Text(string="Year of Passing Secondary State Board")
    yop_sr_secondry = fields.Text(string="Year of Passing Sr. Secondary State Board")
    yop_bachelor = fields.Text(string="Year of Passing Bachelor University")
    yop_master = fields.Text(string="Year of Passing Master University")
    hometown = fields.Text(string='Hometown State/City')
    relevant_skill = fields.Text(string="Relevant Skills")
    already_diploma = fields.Selection([('yes', 'Yes'),
                                        ('no', 'No')],
                                        help="Have you already taken IT training diploma previously"
                                             "yes" "no")

    start_training = fields.Selection([('within in 15 days', 'within in 15 days'),
                                       ('within in 30 days', 'within in 30 days'),
                                       ('within in 2 months', 'within in 2 months')],
                                        help="When would you like to start training"
                                             "within in 15 days"
                                             "within in 30 days"
                                             "within in 2 months")
    form_type = fields.Selection([('training_enquiry_form', 'Training Enquiry Form'),
                                  ('session_registration_form', 'Session Registration Form'),
                                  ('internship', 'Internship Form')], string="Form Type")
    session = fields.Selection([('online', 'Online'),
                                ('offline', 'Offline'),], string="Session Type (Online/Offline)")
    
    about_bancom = fields.Selection(
        [
            # (value_to_store, 'Label_to_Show')
            ('college', 'College / University'),
            ('linkedin', 'LinkedIn'),
            ('website', 'Website / Google'),
            ('friend', 'Friend / Referral'),
            ('social_media', 'Social Media (Instagram, etc.)'),
            ('other', 'Other')
        ],
        string="How did you find out about Bancom"
    )
    session_date = fields.Date(string="Session Date")
    # internship Fields
    internship = fields.Char(string="Internship #")
    full_name = fields.Char(string="Full Name")
    college_name = fields.Char(string="College Name")
    course = fields.Selection(
        [
            # (value_to_store, 'Label_to_Show')
            ('programming_language', 'Programming Language'),
            ('salceforce_admin','Salesforce Admin'),
            ('salcesforce_development', 'Salesforce Development'),
            ('devops', 'DevOps'),
            ('it_fundamentals', 'IT Fundamentals'),
            ('qa_fundamentals', 'QA Fundamentals'),
            ('data_clouds', 'Data & Clouds'),
            ('marketing_clouds','Marketing Clouds'),
            ('business_analyst_fundamentals', 'Business Analyst Fundamentals'),
        ],
        string="Course"
    )
    
    type_session = fields.Selection([('winter', 'Winter'),
                                     ('summer', 'Summer'),
                                     ], string="Internship Session Type")
    internship_id = fields.Many2one('student.internship')


class PaymentLinkWizard(models.TransientModel):
    _inherit = 'payment.link.wizard'
    _description = "Generate Payment Link"

    @api.depends(
        'description', 'amount', 'currency_id', 'partner_id', 'company_id',
        'payment_provider_selection',
    )
    def _compute_link(self):
        for payment_link in self:
            related_document = self.env[payment_link.res_model].browse(payment_link.res_id)
            base_url = related_document.get_base_url()  # Don't generate links for the wrong website
            url = 'https://bancom.io'
            url_params = {
                'reference': payment_link.description,
                'amount': self.amount,
                'access_token': self._get_access_token(),
                **self._get_additional_link_values(),
            }
            if payment_link.payment_provider_selection != 'all':
                url_params['provider_id'] = str(payment_link.payment_provider_selection)
            # payment_link.link = f'{base_url}/payment/pay?{urls.url_encode(url_params)}'
            payment_link.link = f'{url}/payment/pay?{urls.url_encode(url_params)}'


class AccountMove(models.Model):
    _inherit = "account.move"

    def payment_action_capture(self):
        self.send_custom_invoice_mail()
        self.send_success_enrollment_mail_to_intern()
        self.send_success_enrollment_mail_to_admin()
        super(AccountMove, self).payment_action_capture()   


    def send_custom_invoice_mail(self):
        email_from = 'upskills@bancom.io'
        email_to = self.partner_id.email 
        template_id = self.env.ref('bancom.custom_payment_success_mail_template').id
        template = self.env['mail.template'].sudo().browse(template_id)
        if template:
                email_values = {
                    'email_to': email_to,
                    'email_from': email_from,
                }
                try:
                    template.send_mail(self.id, force_send=True, email_values=email_values)
                except Exception as e:
                    print(f"Error sending email: {e}")
        else:
            print("Mail template not found or template_id is incorrect")


    def send_success_enrollment_mail_to_intern(self):
        intern_obj = self.env['student.internship'].sudo().search([('email','=',self.partner_id.email)],limit=1)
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
                                            <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/><br/>

                                            <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Thank you for Applying for the BANCOM Internship Carnival!</span>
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
                                                Dear <strong>{intern_obj.full_name}</strong>,<br/><br/>

                                                Thank you for your interest in the <strong>Bancom Internship Carnival</strong>. We have received your details; our team will review your suitability for the program and will get back to you shortly.<br/><br/>

                                                Attached, you will find a <strong>PDF guide</strong> designed to help you <strong>excel</strong> in the course you've chosen. This guide will provide you with valuable insights into the <strong>overall process</strong> and expectations.<br/><br/>

                                                Please feel free to share this PDF with your friends and batchmates who might also be interested in participating in this program based on their preferences.<br/><br/>

                                                Get a sneak peek of our office culture and hear from past students on YouTube: <a href="https://www.youtube.com/@bancomio">https://www.youtube.com/@bancomio</a> and Instagram: <a href="https://www.instagram.com/bancom.io">https://www.instagram.com/bancom.io</a><br/><br/>

                                                Have questions about <strong>Bancom courses</strong> and how they work? Visit our website to learn more: <a href="http://www.bancom.io">www.bancom.io</a> and keep your queries for us.<br/><br/>

                                                <t t-out="object.wizard_id.welcome_message or ''">Warm Regards,<br/>Bancom Team<br/></t>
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
                                                | <a t-attf-href="'%s' % {{ object.user_id.company_id.website }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.website or ''">https://www.bancom.io</a>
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

        course_to_attachment = {
            'business_analyst_internship': 'Business Analyst - Process flow.pdf',
            'business_management_internship': 'Business Management - Process flow.pdf',
            'digital_marketing_internship': 'Digital Marketing - Process flow.pdf',
            'human_resource_internship': 'Human Resource - Process flow.pdf',
            'it_internship': 'Information Technology - Process flow.pdf',
            'quality_assurance_internship': 'Quality Assurance - Process flow.pdf',
        }

        normalized_course_name = intern_obj.course.replace(' ', '_').lower()
        # Get the corresponding attachment name
        attachment_name = course_to_attachment.get(normalized_course_name)
        
        # Initialize attachment variables
        attachment_id = None
        attachment_content = None
        
        # Retrieve the attachment if it exists
        if attachment_name:
            attachment = self.env['ir.attachment'].sudo().search([
                ('name', '=', attachment_name),
                ('res_model', '=', 'crm.lead')
            ], limit=1)
            if attachment:
                attachment_id = attachment.id
                attachment_content = attachment.datas
        
        # Prepare the email dictionary
        email_dict = {
            'subject': 'Internship Enrollment Request',
            'body_html': body,
            'email_to': intern_obj.email,
            'auto_delete': False,
            'email_from': 'upskills@bancom.io',
        }
        
        # Include the attachment if it exists
        if attachment_id:
            email_dict['attachment_ids'] = [(0, 0, {
                'name': attachment_name,
                'datas': attachment_content,
                'type': 'binary',
                'mimetype': 'application/pdf'
            })]
        
        mail_id = self.env['mail.mail'].sudo().create(email_dict)
        mail_id.sudo().send()

    def send_success_enrollment_mail_to_admin(self):
        intern_obj = self.env['student.internship'].sudo().search([('email','=',self.partner_id.email)],limit=1)
        body1 = f"""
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
                                            <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/><br/>

                                            <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Internship Details Received</span>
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

                                                Dear Admin,<br/> <br/>

                                                Here are the enrollment details of the candidate for Internship:<br><br>

                                                Candidate Name: {intern_obj.full_name}<br>
                                                College Name: {intern_obj.college_name}<br>
                                                Course: {intern_obj.course}<br>
                                                Email:  {intern_obj.email}<br>
                                                Contact Number: {intern_obj.contact_no}<br>
                                                message: {intern_obj.message}<br><br>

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

        admin_email_dict = {
                        'subject': 'Internship Enrollment Request',
                        'body_html': body1,
                        'email_to': 'upskills@bancom.io',
                        'email_cc': 'manisha@bancom.io',
                        'email_bcc':'manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                        'auto_delete': False,
                        'email_from': 'upskills@bancom.io',
                    }
        admin_mail_id = self.env['mail.mail'].sudo().create(admin_email_dict)
        admin_mail_id.sudo().send()