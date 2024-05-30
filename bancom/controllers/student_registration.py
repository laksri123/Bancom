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

class RegistrationForm(http.Controller):
    @http.route('/registration-form', auth='public', type='http', website=True)
    def customer_reg(self):
        return http.request.render('bancom.student_registration_website_form')

    @http.route('/form/registration-form/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def student_registration_website_form(self, model_name, **kwargs):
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
                if request.env['ir.http']._verify_request_recaptcha_token('student_registration_website_form'):
                    # request.params was modified, update kwargs to reflect the changes
                    kwargs = dict(request.params)
                    kwargs.pop('model_name')
                    return self._handle_student_registration_form(model_name, **kwargs)
            error = _("Suspicious activity detected by Google reCaptcha.")
        except (ValidationError, UserError) as e:
            error = e.args[0]
        return json.dumps({
            'error': error,
        })

    def _handle_student_registration_form(self,model_name,**kwargs):       
        response = json.dumps(kwargs)
        registration_ob = request.env['student.registration']
        first_name = kwargs.get('first_name')
        last_name = kwargs.get('last_name')
        father_name = kwargs.get('father_name')
        mother_name = kwargs.get('mother_name')
        gender = kwargs.get('gender')
        dob = kwargs.get('dob')
        course_name = kwargs.get('course')
        phone_no = kwargs.get('phone_no')        
        permanent_address = kwargs.get('permanent_address')
        current_address = kwargs.get('current_address')
        city = kwargs.get('city')
        state = kwargs.get('state')
        district = kwargs.get('district')
        aadhar = kwargs.get('aadhar')
        experience = kwargs.get('experience')
        college_name = kwargs.get('college_name')
        subject = kwargs.get('subject')
        yop = kwargs.get('yop')
        percentage = kwargs.get('experience')
        # upload_img = kwargs.get('candidate_image')
        registration = registration_ob.sudo().create({
            'first_name': first_name,
            'last_name': last_name,
            'father_name': father_name,
            'mother_name': mother_name,
            'gender': gender, 
            'dob': dob,
            'course_name': course_name,
            'phone_no': phone_no,
            'permanent_address': permanent_address,
            'current_address': current_address,
            'city': city,
            'state': state,
            'district': district,
            'aadhar': aadhar,
            'experience': experience,
            # 'upload_img':upload_img,
            'college_name':college_name,
            'subject':subject,
            'yop':yop,
            'percentage':percentage,
        })          
        # body = f"""
        #     <html>
        #     <body>
        #     <p style="color:black">Dear {first_name},</p>
            
        #     <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
            
        #     <ul style="list-style: none; padding: 0; margin: 0; color:black">
        #         <li><b style="color:black">Last Name:</b> {last_name}</li>
        #         <li><b style="color:black">Father Name: {father_name}</b></li>
        #         <li><b style="color:black">Mother Name:</b> {mother_name}</li>
        #         <li><b style="color:black">Gender:</b> {gender}</li>

        #         <li><b style="color:black">Date Of Birth:</b> {dob}</li>
        #         <li><b style="color:black">Course Name: {course_name}</b></li>
        #         <li><b style="color:black">Phone No:</b> {phone_no}</li>
        #         <li><b style="color:black">Permanent Address:</b> {permanent_address}</li>

        #         <li><b style="color:black">Current Address:</b> {current_address}</li>
        #         <li><b style="color:black">City: {city}</b></li>
        #         <li><b style="color:black">State:</b> {state}</li>
        #         <li><b style="color:black">District:</b> {district}</li>

        #         <li><b style="color:black">Aadhar:</b> {aadhar}</li>
        #         <li><b style="color:black">Experience: {experience}</b></li>
        #     </ul>
            
        #     <p style="color:black">We will review your application and get back to you shortly. If you have any questions or need further assistance, please feel free to contact us.</p>
            
        #     <p style="color:black">Best regards,<br>
        #     Bancom</p>
        #     </body>
        #     </html>
        #     """
        # email_dict = {
        #             'subject': 'Bancom Registration Detail',
        #             'body_html': body,
        #             'email_to':  'amit@cloudsciencelabs.com',
        #             'email_cc': 'manishagehlot@cloudsciencelabs.com',
        #             'auto_delete': False,
        #             'email_from': 'upskills@bancom.io',
        #     }
        # mail_id = request.env['mail.mail'].sudo().create(email_dict)
        # mail_id.sudo().send()
        return json.dumps({'id': response})