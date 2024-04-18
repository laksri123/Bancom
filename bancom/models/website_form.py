# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo.addons.phone_validation.tools import phone_validation
from odoo.addons.website_crm.controllers import website_form
from urllib.parse import parse_qs
from odoo.http import request
import json

class CustomWebsiteForm(website_form.WebsiteForm):

    def _handle_website_form(self, model_name, **kwargs):
        res = super()._handle_website_form(model_name, **kwargs)
        first_name = kwargs.get('first_name')
        last_name = kwargs.get('last_name')
        email_from = kwargs.get('email_from')
        phone = kwargs.get('phone')
        yop_secondry = kwargs.get('yop_secondry')
        yop_sr_secondry = kwargs.get('yop_sr_secondry')
        yop_bachelor = kwargs.get('yop_bachelor')
        yop_master = kwargs.get('yop_master')
        hometown = kwargs.get('hometown')
        about_bancom = kwargs.get('about_bancom')
        already_diploma = kwargs.get('already_diploma')
        relevant_skill = kwargs.get('relevant_skill')
        start_training = kwargs.get('start_training')
        vals = json.loads(res)

        crm_ob = request.env['crm.lead'].browse(vals.get('id')).sudo()
        crm_ob.write({
                'name':first_name + " " + last_name,
                'contact_name':  first_name + " " + last_name,
                'first_name': first_name,
                'last_name': last_name, 
                'email_from': email_from,
                'phone': phone,
                'yop_secondry': yop_secondry,
                'yop_sr_secondry': yop_sr_secondry,
                'yop_bachelor' : yop_bachelor,
                'yop_master': yop_master,
                'hometown': hometown,
                'about_bancom': about_bancom,
                'already_diploma': already_diploma,
                'relevant_skill': relevant_skill,
                'start_training': start_training,
                })

        body = f"""
        <html>
        <body>
        <p style="color:black">Dear {first_name.capitalize()} {last_name.capitalize()},</p>
        
        <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
        
        <ul style="list-style: none; padding: 0; margin: 0; color:black">
            <li><b style="color:black">Name:</b> {first_name + " " + last_name}</li>
            <li><b style="color:black">Phone:</b> {phone}</li>
            <li><b style="color:black">Email: {email_from}</b></li>
            <li><b style="color:black">Year of Passing Secondary:</b> {yop_secondry}</li>
            <li><b style="color:black">Year of Passing Senior Secondary:</b> {yop_sr_secondry}</li>
            <li><b style="color:black">Year of Passing Bachelor:</b> {yop_bachelor}</li>
            <li><b style="color:black">Skills:</b> {relevant_skill}</li>
        </ul>
        
        <p style="color:black">We will review your application and get back to you shortly. If you have any questions or need further assistance, please feel free to contact us.</p>
        
        <p style="color:black">Best regards,<br>
        Bancom</p>
        </body>
        </html>
        """
        email_dict = {
                'subject': 'Bancom Inquiry',
                'body_html': body,
                'email_to': email_from,
                'email_cc': 'csl@yopmail.com',
                'auto_delete': False,
                'email_from': 'csl@yopmail.com',
        }

        mail_id = request.env['mail.mail'].sudo().create(email_dict)
        mail_id.sudo().send()
        return json.dumps({'id': res})        
            
    def insert_record(self, request, model, values, custom, meta=None):
        if model.model == 'crm.lead':
            if 'name' not in values:
                custom_dict = parse_qs(custom)
                first_name = custom_dict.get('first_name', [''])[0]
                last_name = custom_dict.get('last_name', [''])[0]
                values['name'] = f"{first_name} {last_name}"
        
        return super(website_form.WebsiteForm, self).insert_record(request, model, values, custom, meta=meta)


        