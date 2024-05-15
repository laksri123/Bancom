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

class InternshipForm(http.Controller):
    @http.route('/internship/enroll', auth='public', type='http', website=True)
    def customer_reg(self):
        # print("=======********Hello*****========")
        return http.request.render('bancom.intership_website_form')

    @http.route('/form/internship/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def internship_website_form(self, model_name, **kwargs):
        # Partial CSRF check, only performed when session is authenticated, as there
        # is no real risk for unauthenticated sessions here. It's a common case for
        # embedded forms now: SameSite policy rejects the cookies, so the session
        # is lost, and the CSRF check fails, breaking the post for no good reason.

         # self._handle_internship_form(model_name, **kwargs)

        csrf_token = request.params.pop('csrf_token', None)
        if request.session.uid and not request.validate_csrf(csrf_token):
            raise BadRequest('Session expired (invalid CSRF token)')

        try:
            # The except clause below should not let what has been done inside
            # here be committed. It should not either roll back everything in
            # this controller method. Instead, we use a savepoint to roll back
            # what has been done inside the try clause.
            with request.env.cr.savepoint():
                if request.env['ir.http']._verify_request_recaptcha_token('internship_website_form'):
                    # request.params was modified, update kwargs to reflect the changes
                    kwargs = dict(request.params)
                    kwargs.pop('model_name')
                    return self._handle_internship_form(model_name, **kwargs)
            error = _("Suspicious activity detected by Google reCaptcha.")
        except (ValidationError, UserError) as e:
            error = e.args[0]
        return json.dumps({
            'error': error,
        })

    def _handle_internship_form(self,model_name,**kwargs):
        
        res = json.dumps(kwargs)
        intern_ob = request.env['student.internship']
        full_name = kwargs.get('full_name')
        college_name = kwargs.get('college_name')
        contact_no = kwargs.get('contact_no')
        email_id = kwargs.get('email_id')
        course = kwargs.get('course')
        location = kwargs.get('location')
        message = kwargs.get('message')
        
        inter = intern_ob.sudo().create({
            'full_name': full_name,
            'college_name': college_name,
            'contact_no': contact_no,
            'email': email_id, 
            'course': course,
            'location': location,
            'message': message,
        })  
        
        body = f"""
            <html>
            <body>
            <p style="color:black">Dear {full_name},</p>
            
            <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
            
            <ul style="list-style: none; padding: 0; margin: 0; color:black">
                <li><b style="color:black">Phone:</b> {contact_no}</li>
                <li><b style="color:black">Email: {email_id}</b></li>
                <li><b style="color:black">Course:</b> {course}</li>
                <li><b style="color:black">Location:</b> {location}</li>
                <li><b style="color:black">Message:</b> {message}</li>
            </ul>
            
            <p style="color:black">We will review your application and get back to you shortly. If you have any questions or need further assistance, please feel free to contact us.</p>
            
            <p style="color:black">Best regards,<br>
            Bancom</p>
            </body>
            </html>
            """
        email_dict = {
                    'subject': 'Bancom Course Enrollment',
                    'body_html': body,
                    'email_to': email_id,
                    'email_cc': 'manishagehlot@cloudsciencelabs.com',
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
            }
        mail_id = request.env['mail.mail'].sudo().create(email_dict)
        mail_id.sudo().send()
        return json.dumps({'id': res})