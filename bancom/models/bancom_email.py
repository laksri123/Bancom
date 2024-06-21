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
    about_bancom = fields.Text(string="How did you find out about Bancom")
    relevant_skill = fields.Text(string="Relavant Skills")
    already_diploma = fields.Selection([('yes', 'yes'),
                                        ('no', 'no')],
                                        help="Have you already taken IT training diploma previously"
                                             "yes" "no")

    start_training = fields.Selection([('within in 15 days', 'within in 15 days'),
                                       ('within in 30 days', 'within in 30 days'),
                                       ('within in 2 months', 'within in 2 months')],
                                        help="When would you like to start training"
                                             "within in 15 days"
                                             "within in 30 days"
                                             "within in 2 months")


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
            payment_link.link = f'{base_url}/payment/pay?{urls.url_encode(url_params)}'
            # payment_link.link = f'{url}/payment/pay?{urls.url_encode(url_params)}'


class AccountMove(models.Model):
    _inherit = "account.move"

    def payment_action_capture(self):
        super(AccountMove, self).payment_action_capture()
        self.send_custom_invoice_mail()        

    def send_custom_invoice_mail(self):
        print("**************************=========send_custom_invoice_mail called===================================================>>")
 
        email_from = 'upskills@bancom.io'
        email_to = self.partner_id.email 
        
        template_id = 18
        template = self.env['mail.template'].sudo().browse(template_id)
        
        if template:
            email_values = {
                'email_to': email_to,
                'email_from': email_from,
            }
            try:
                template.send_mail(self.id, force_send=True, email_values=email_values)
                print("EMAIL SEND==========================================================xx")
            except Exception as e:
                print(f"Error sending email: {e}")
                print("ERROE==========================================================xx")

        else:
            print("Mail template not found or template_id is incorrect")
            print("ERROE==NOT TEMP========================================================xx")