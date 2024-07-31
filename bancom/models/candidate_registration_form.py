# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api
from odoo.addons.phone_validation.tools import phone_validation
from odoo.addons.website_crm.controllers import website_form
from urllib.parse import parse_qs
from odoo.http import request
import json
import random
import string
from odoo.exceptions import UserError

class CandidateRegistrationForm(website_form.WebsiteForm):

    def _handle_website_form(self, model_name, **kwargs):
        email_from = kwargs.get('email_from')
        kwargs['email_from'] = email_from.lower()
        contact_name = kwargs.get('contact_name')
        phone = kwargs.get('phone')
        partner_name = kwargs.get('partner_name')
        name = kwargs.get('name')
        description = kwargs.get('description')
        subject = kwargs.get('subject')
        crm_ob = request.env['crm.lead'].browse(kwargs.get('id')).sudo()
        existing_user = crm_ob.sudo().search([('email_from', '=', email_from)])
        if existing_user: 
           return json.dumps({'error': "User Already exists"})
        else: 
            res = super()._handle_website_form(model_name, **kwargs)
            body = f"""
            <html>
            <body>
            <p style="color:black">Dear {name},</p>
            <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
            <ul style="list-style: none; padding: 0; margin: 0; color:black">
                <li><b style="color:black">Name:</b> {name}</li>
                <li><b style="color:black">Phone:</b> {phone}</li>
                <li><b style="color:black">Email:</b>{email_from}</li>
                <li><b style="color:black">Subject:</b>{subject}</li>
                <li><b style="color:black">Question:</b>{description}</li>
            </ul>
            <p style="color:black">We will review your application and get back to you shortly. If you have any questions or need further assistance, please feel free to contact us.</p>
            <p style="color:black">Best regards,<br>
            Bancom</p>
            </body>
            </html>
            """
            email_dict = {
                'subject': 'Thank you for connecting with us',
                'body_html': body,
                'email_to': email_from,
                'email_cc': 'manisha@bancom.io',
                #'email_bcc':'manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                'auto_delete': False,
                'email_from': 'upskills@bancom.io',
            }
            mail_id = request.env['mail.mail'].sudo().create(email_dict)
            mail_id.sudo().send()
            return json.dumps({'id': res})
