# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
import base64
import json

from markupsafe import escape
from psycopg2 import IntegrityError
from werkzeug.exceptions import BadRequest
from odoo.addons.website_crm.controllers import website_form
from odoo import http, SUPERUSER_ID, _, _lt
from odoo.http import request
from odoo.tools import plaintext2html
from odoo.addons.base.models.ir_qweb_fields import nl2br
from odoo.exceptions import AccessDenied, ValidationError, UserError
from odoo.tools.misc import hmac, consteq

class CandidateRegistrationForm(http.Controller):
    # @http.route('/registration', auth='public', type='http', website=True)
    # def customer_reg(self):
    #     return http.request.render('bancom.candidate_registration_website_form')

    @http.route('/form/website/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def website_form(self, model_name, **kwargs):
        # Partial CSRF check, only performed when session is authenticated, as there
        # is no real risk for unauthenticated sessions here. It's a common case for
        # embedded forms now: SameSite policy rejects the cookies, so the session
        # is lost, and the CSRF check fails, breaking the post for no good reason.
        csrf_token = request.params.pop('csrf_token', None)
        if request.session.uid and not request.validate_csrf(csrf_token):
            raise BadRequest('Session expired (invalid CSRF token)')

        try:
            # The except clause below should not let what has been done inside
            # here be committed. It should not either roll back everything in
            # this controller method. Instead, we use a savepoint to roll back
            # what has been done inside the try clause.
            with request.env.cr.savepoint():
                if request.env['ir.http']._verify_request_recaptcha_token('website_form'):
                    # request.params was modified, update kwargs to reflect the changes
                    kwargs = dict(request.params)
                    kwargs.pop('model_name')
                    return self._handle_candidate_registration_form(model_name, **kwargs)
            error = _("Suspicious activity detected by Google reCaptcha Hellooooo.")
        except (ValidationError, UserError) as e:
            error = e.args[0]
        return json.dumps({
            'error': error,
        })

    def _handle_candidate_registration_form(self,model_name,**kwargs):
            email_from = kwargs.get('email_from')
            vals = json.loads(json.dumps(kwargs))
            crm_ob = request.env['crm.lead'].browse(vals.get('id')).sudo()
            res = json.dumps(kwargs) 
            name  = kwargs.get('contact_name')
            first_name = kwargs.get('first_name')
            last_name = kwargs.get('last_name')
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
            existing_user = crm_ob.sudo().search([('email_from', '=', email_from)])

            if existing_user:
                existing_user.write({
                    'name': first_name + " " + last_name,
                    'contact_name': first_name + " " + last_name,
                    'first_name': first_name,
                    'last_name': last_name, 
                    'email_from': email_from.lower(),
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
            else:
                crm_ob.create({
                    'name': first_name + " " + last_name,
                    'contact_name': first_name + " " + last_name,
                    'first_name': first_name,
                    'last_name': last_name, 
                    'email_from': email_from.lower(),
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
            <p style="color:black">Dear {first_name + " " + last_name},</p>
            
            <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
            
            <ul style="list-style: none; padding: 0; margin: 0; color:black">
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
                    'subject': 'Bancom Training Inquiry',
                    'body_html': body,
                    'email_to': email_from,
                    'email_cc': 'manisha@bancom.io',
                    #'email_bcc':'manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                    'auto_delete': False,
                    'email_from': 'csl@yopmail.com',
            }
            mail_id = request.env['mail.mail'].sudo().create(email_dict)
            mail_id.sudo().send()
            return json.dumps({'id': res})                  
                   
            
