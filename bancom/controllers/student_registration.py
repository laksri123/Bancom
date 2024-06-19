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
            'college_name':college_name,
            'subject':subject,
            'yop':yop,
            'percentage':percentage,
        })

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

                        <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Registration Details</span>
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

                            Dear {first_name + " " + last_name},<br/> <br/>

                            Thank you for trusting us with your learning journey!<br><br>

                            We are pleased to onboard you to a bright and rewarding career journey with us.<br><br>

                            Whether you are joining us for Internship Program or the Salesforce Training, We cant wait to see the positive impact you will make at BANCOM.<br><br>

                            Congratulations and Welcome to BANCOM family!<br><br>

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
                    'subject': 'Welcome to BANCOM! Your Next Step Begins Now',
                    'body_html': body,
                    'email_to':  request.env.user.login,
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
                    'email_cc': 'manisha@bancom.io,manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
            }
        user_mail_id = request.env['mail.mail'].sudo().create(email_dict)
        user_mail_id.sudo().send()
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
                        <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/>

                        <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Registration Details</span>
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

                            Following are the details received from the candidate via Registraion Form<br><br>

                            First Name: {first_name} <br>
                            Last Name: {last_name} <br>
                            Gender: {gender} <br>
                            DOB: {dob}<br>
                            Course Name: {course_name}<br>
                            Phone no: {phone_no}<br>
                            Current Address: {current_address}<br>
                            City: {city}<br>
                            Experience: {experience} <br>                          
                            College Name:{college_name} <br>                          
                            Year Of Passing:{yop}<br>
                            Percentage:{percentage}  <br>                    
                           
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
                    'subject': 'Welcome to BANCOM! Your Next Step Begins Now',
                    'body_html': body1,
                    'email_to': 'upskills@bancom.io',
                    'email_cc': 'manisha@bancom.io,manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
            }
        mail_id = request.env['mail.mail'].sudo().create(email_admin)
        mail_id.sudo().send()
        return json.dumps({'id': response})