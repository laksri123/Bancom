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
    @http.route('/training-enquiry', auth='public', type='http', website=True)
    def customer_reg(self):
        return http.request.render('bancom.custom_registration_website_form')

    @http.route('/form/website/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def website_form(self, model_name, **kwargs):
        # Partial CSRF check, only performed when session is authenticated, as there
        # is no real risk for unauthenticated sessions here. It's a common case for
        # embedded forms now: SameSite policy rejects the cookies, so the session
        # is lost, and the CSRF check fails, breaking the post for no good reason.
        csrf_token = request.params.pop('csrf_token', None)
        print("csrf_token=======>",csrf_token)
        if request.session.uid and not request.validate_csrf(csrf_token):
            raise BadRequest('Session expired (invalid CSRF token)')

        try:
            # The except clause below should not let what has been done inside
            # here be committed. It should not either roll back everything in
            # this controller method. Instead, we use a savepoint to roll back
            # what has been done inside the try clause.
            with request.env.cr.savepoint():
                print("request.env['ir.http']._verify_request_recaptcha_token('enquiry_form'):====>",request.env['ir.http']._verify_request_recaptcha_token('enquiry_form'))
                if request.env['ir.http']._verify_request_recaptcha_token('website_form'):
                    print("token is verifried=====>")
                    # request.params was modified, update kwargs to reflect the changes
                    kwargs = dict(request.params)
                    kwargs.pop('model_name')
                    return self._handle_registration_form(model_name, **kwargs)
            error = _("Suspicious activity detected by Google reCaptcha.")
        except (ValidationError, UserError) as e:
            print("error-msg=====>",e)
            error = e.args[0]
        return json.dumps({
            'error': error,
        })

    def _handle_registration_form(self,model_name,**kwargs):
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

                                            <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Training Enquiry Details</span>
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

                                                Thank you for interest in Bancom Internship Training Carnival. We have received your details, our team will review your suitability for the program and will get back to you shortly<br><br>

                                                Meanwhile, get a sneak peek of our office culture and hear from past students on Youtube:  https://www.youtube.com/@bancomio<br><br>

                                                Have questions about BANCOM courses and how they work? Visit our website to learn more: www.bancom.io and keep your queries for us.<br><br>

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
                    'subject': 'Bancom Training Enquiry',
                    'body_html': body,
                    'email_to': email_from,
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
            }
            mail_id = request.env['mail.mail'].sudo().create(email_dict)
            mail_id.sudo().send()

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

                                            <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Bancom Training Enquiry</span>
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

                                                Internship Training Program - Candidate Details.<br><br>

                                                Candidate Name: {first_name + " " + last_name}<br>
                                                Email id: {email_from} <br>
                                                Phone no: {phone} <br>
                                                Year of Passing Secondary: {yop_secondry}<br>
                                                Year of Passing Sr. Secondary: {yop_sr_secondry}<br>
                                                Year of Passing Bachelor: {yop_bachelor}<br>
                                                Year of passiing Master: {yop_master}<br>
                                                About The Bancom: {about_bancom}<br>
                                                Already Diploma: {already_diploma}<br>
                                                Relevant Skill: {relevant_skill}<br>
                                                Start Training: {start_training}<br>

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
                    'subject': 'Bancom Training Enquiry',
                    'body_html': body1,
                    'email_to': 'upskills@bancom.io',
                    'email_cc': 'manisha@bancom.io,manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                    'auto_delete': False,
                    'email_from': 'upskills@bancom.io',
            }
            admin_mail_id = request.env['mail.mail'].sudo().create(admin_email_dict)
            admin_mail_id.sudo().send()

            return json.dumps({'id': res})
