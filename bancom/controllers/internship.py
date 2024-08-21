# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
import base64
import json
import werkzeug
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
from odoo import fields, models
from werkzeug import urls

class InternshipForm(http.Controller):
    @http.route('/internship/enroll', auth='public', type='http', website=True)
    def customer_reg(self):
        return http.request.render('bancom.internship_website_form')

    @http.route('/basic/pass/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def internship_basic_pass_form(self, model_name, **kwargs):
        return  self._handle_basic_internship_form(**kwargs)


    def _handle_basic_internship_form(self,**kwargs):
        res = json.dumps(kwargs)
        intern_ob = request.env['student.internship']
        full_name = kwargs.get('full_name')
        college_name = kwargs.get('college_name')
        contact_no = kwargs.get('contact_no')
        email_id = kwargs.get('email_id')
        email_id = kwargs.get('email_id').lower() if kwargs.get('email_id') else None
        course = kwargs.get('course')
        message = kwargs.get('message')
        college_internship = kwargs.get('college_internship')
        fee_product = request.env['product.template'].sudo().search([('training_product','=',True)],limit=1)
        partner_obj = request.env['res.partner']
        sale_order_obj = request.env['sale.order']
        existing_user = intern_ob.sudo().search([('email', '=', email_id)])
        if existing_user:
           return json.dumps({
                   'error': "You are already registered with this email.",
                   'error_title': "Already Registered",
                   'duplicate_user': True
                                })
        else:
            #creating internship record 
            inter = intern_ob.sudo().create({
                'full_name': full_name,
                'college_name': college_name,
                'contact_no': contact_no,
                'email': email_id, 
                'course': course,
                'message': message,
                # 'partner_id':partner.id,
                'internship_pass':'basic',
                'college_internship':college_internship
            }) 
            return  json.dumps({
                     'redirect_page':'/internship-thankyou'
            }) 
        

    @http.route('/internship/form/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def internship_website_form(self, model_name, **kwargs):
        return  self._handle_internship_form(**kwargs)


    def _handle_internship_form(self,**kwargs):
        
        # Set CORS headers
        response = http.Response()
        response.headers['Access-Control-Allow-Origin'] = 'https://bancom.io'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        res = json.dumps(kwargs)
        intern_ob = request.env['student.internship']
        full_name = kwargs.get('full_name')
        college_name = kwargs.get('college_name')
        contact_no = kwargs.get('contact_no')
        email_id = kwargs.get('email_id')
        email_id = kwargs.get('email_id').lower() if kwargs.get('email_id') else None
        course = kwargs.get('course')
        message = kwargs.get('message')
        fee_product = request.env['product.template'].sudo().search([('training_product','=',True)],limit=1)
        partner_obj = request.env['res.partner']
        sale_order_obj = request.env['sale.order']
        existing_user = partner_obj.sudo().search([('email', '=', email_id)])
        intern_count_by_course = intern_ob.sudo().search_count([('course', '=', course)])
        intern_count = intern_ob.sudo().search_count([])
        if existing_user:
            partner_id = request.env['res.partner'].sudo().search([('email', '=', existing_user.email)], limit=1)
            invoice_id = request.env['account.move'].sudo().search([('partner_id', '=', partner_id.id), ('move_type', '=', 'out_invoice')], limit=1)
            payment_pending = request.env['payment.transaction'].sudo().search([
                ('invoice_ids', 'in', invoice_id.id),
                ('state', 'in', ['pending', 'authorized'])
            ])
            payment_confirm = request.env['payment.transaction'].sudo().search([
                ('invoice_ids', 'in', invoice_id.id),
                ('state', 'in', ['done'])
            ],limit=1)
            payment_cancelled =  request.env['payment.transaction'].sudo().search([
                ('invoice_ids', 'in', invoice_id.id),
                ('state', 'in', ['cancel','error'])
            ],limit=1)
            # if payment is in pending ,draft or authorized state 
            if payment_pending:
                msg = "Your payment for %s is currently in a pending state. We are processing your transaction, and it will be completed shortly." % (invoice_id.name)
                return json.dumps({
                   'error': msg,
                   'error_title': "Payment Status: Pending",
                   'payment_pending': True
                                }) 
            # if payment is already done 
            elif payment_confirm:
               return json.dumps({
                   'error': "You are already registered with this email.",
                   'error_title': "Already Registered",
                   'duplicate_user': True
                                })
            # if payment state is in error or cancel
            elif payment_cancelled:
                intern_ob = intern_ob.sudo().search([('email', '=', email_id)], limit=1, order="id desc")
                invoice_id.write({'course':course })
                intern_ob.write({'full_name': full_name})
                intern_ob.write({'email': email_id})
                intern_ob.write({'course': course})
                intern_ob.write({'college_name': college_name})
                intern_ob.write({'contact_no': contact_no})
                intern_ob.write({'message': message})
                partner_id.write({'name': full_name})
                partner_id.write({'email': email_id})
                partner_id.write({'phone': contact_no})
                existing_link_wizard = request.env['payment.link.wizard'].sudo().search([
                    ('res_model', '=', 'account.move'),
                    ('res_id', '=', invoice_id.id)
                ], limit=1)
                if existing_link_wizard:
                    payment_link = existing_link_wizard.link
                else:
                    # Generate a new payment link
                    payment_link_wizard = request.env['payment.link.wizard'].sudo().create({
                        'res_model': 'account.move',
                        'res_id': invoice_id.id,
                        'description': invoice_id.name,
                        'amount': invoice_id.amount_total,
                        'payment_provider_selection': 'all',
                        'partner_id': invoice_id.partner_id.id,
                        'currency_id': invoice_id.currency_id.id,
                    })
                    payment_link_wizard._compute_link()
                    # Retrieve the generated payment link
                    payment_link = payment_link_wizard.link
                   
                return json.dumps({
                              'id': partner_id.id,
                              'error': "Your payment has been cancelled. Please click the button below to complete your payment.",
                              'error_title':"Payment Status: Cancelled",
                              'continue_payment_link':payment_link,
                              'payment_cancelled':True})

            # If payment process not done by user. Redirecting again to the payment link.
            else:
                course = kwargs.get('course')
                intern_ob = intern_ob.sudo().search([('email', '=', email_id)], limit=1, order="id desc")
                existing_link_wizard = request.env['payment.link.wizard'].sudo().search([
                    ('res_model', '=', 'account.move'),
                    ('res_id', '=', invoice_id.id)
                ], limit=1)
                invoice_id.write({'course':course })
                intern_ob.write({'full_name': full_name})
                intern_ob.write({'email': email_id})
                intern_ob.write({'course': course})
                intern_ob.write({'college_name': college_name})
                intern_ob.write({'contact_no': contact_no})
                intern_ob.write({'message': message})
                partner_id.write({'name': full_name})
                partner_id.write({'email': email_id})
                partner_id.write({'phone': contact_no})
                if existing_link_wizard:
                    payment_link = existing_link_wizard.link
                else:
                    # Generate a new payment link
                    payment_link_wizard = request.env['payment.link.wizard'].sudo().create({
                        'res_model': 'account.move',
                        'res_id': invoice_id.id,
                        'description': invoice_id.name,
                        'amount': invoice_id.amount_total,
                        'payment_provider_selection': 'all',
                        'partner_id': invoice_id.partner_id.id,
                        'currency_id': invoice_id.currency_id.id,
                    })
                    payment_link_wizard._compute_link()
                    # Retrieve the generated payment link
                    payment_link = payment_link_wizard.link
                   
                return json.dumps({
                              'id': partner_id.id,
                              'error': "Your payment process has not been completed yet. Please click the button below to complete your payment.",
                              'error_title':"Payment Status: Not Completed",
                              'continue_payment_link':payment_link,
                              'payment':False})

        else:
            if intern_count_by_course > 198:
                inter = intern_ob.sudo().create({
                    'full_name': full_name,
                    'college_name': college_name,
                    'contact_no': contact_no,
                    'email': email_id, 
                    'course': course,
                    'message': message,
                    # 'partner_id':partner.id,
                })   
                normalized_course_name = course.replace(' ', '_').lower()
                # return request.redirect('/better-luck/%s' % kwargs.get('course'))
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
                                            <h1 style="text-align: center;">Oops! We've Hit the 200 Mark!</h1>
                                            <p>We can consider only <span style="font-weight: bold;">top 200 applicants</span> for this course, and they are all taken. As we already mentioned in our terms & conditions clause, we can consider only top 200 applicants on a first come, first serve basis. However, don’t worry! We offer many other programs that you can consider. If you still want to do an internship, don’t lose hope. Please <span style="font-weight: bold;">reach out to our team</span>, and they can suggest the best options available for you. We understand how important this is for you, and we are here to help. Your satisfaction is our priority, and we will do our best to meet your needs.</p>
                                            <div style="margin-top: 20px;">
                                                <p><span style="font-weight: bold;">Email:</span> upskills@bancom.io <br/>
                                                <span style="font-weight: bold;">Phone:</span> +91 8306723901</p>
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

                # Prepare the email dictionary
                email_dict = {
                        'subject': 'Bancom Internship Application',
                        'body_html': body,
                        'email_to': email_id,
                        'auto_delete': False,
                        'email_from': 'upskills@bancom.io',
                }    
                mail_id = request.env['mail.mail'].sudo().create(email_dict)
                mail_id.sudo().send()                
                
                msg = "The enrollment limit for this course has been exceeded. We have saved your details and will notify you when a spot becomes available"
                return json.dumps({'error':msg,'error_title':"Course Limit Exceed","course_name":normalized_course_name ,'course_limit_exceed': True})

            elif intern_count > 1198:
                inter = intern_ob.sudo().create({
                    'full_name': full_name,
                    'college_name': college_name,
                    'contact_no': contact_no,
                    'email': email_id, 
                    'course': course,
                    'message': message,
                    # 'partner_id':partner.id,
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
                                                Dear <strong>{full_name}</strong>,<br/><br/>
                                            
                                                Thank you for your interest in the <strong>Bancom Internship Carnival</strong>. Unfortunately, we regret to inform you that the registration limit has been reached and we are unable to accept more users at this time.<br/><br/>
                                            
                                                We encourage you to stay updated for future opportunities and new programs that we may offer. You can find more details and keep an eye on upcoming opportunities on our website: <a href="http://www.bancom.io">www.bancom.io</a>.<br/><br/>
                                            
                                                Please feel free to share this information with your friends and batchmates who might also be interested in participating in our future programs.<br/><br/>
                                            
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

                # Prepare the email dictionary
                email_dict = {
                        'subject': 'Internship Enrollment Request',
                        'body_html': body,
                        'email_to': email_id,
                        'auto_delete': False,
                        'email_from': 'upskills@bancom.io',
                }    
                mail_id = request.env['mail.mail'].sudo().create(email_dict)
                mail_id.sudo().send()
                normalized_course_name = course.replace(' ', '_').lower()
                msg = "The total user limit has been exceeded. We have saved your details and will notify you when a spot becomes available."
                return json.dumps({'error': msg,'error_title':"Users Limit Exceed","course_name":normalized_course_name ,'total_limit_exceed': True})
    
            else :
                    # creating partner record
                    partner = partner_obj.sudo().create({
                    'name': full_name,
                    'email':email_id,
                    'company_id': False,
                    'phone' :contact_no,
                    })

                    #creating internship record 
                    inter = intern_ob.sudo().create({
                        'full_name': full_name,
                        'college_name': college_name,
                        'contact_no': contact_no,
                        'email': email_id, 
                        'course': course,
                        'message': message,
                        'partner_id':partner.id,
                        'internship_pass':'premium'
                    })  

                    #creating sales order against the partner 
                    sale_order = sale_order_obj.sudo().create({
                        'partner_id': partner.id,
                        'order_line': [(0, 0, {
                            'product_id': fee_product.id,
                            'name': fee_product.name,
                            'product_uom_qty': 1,
                            'price_unit': fee_product.standard_price,
                        })]
                    })

                    # confirming sale order
                    sale_order.action_confirm()
                
                    # creating invoice 
                    invoice_lines = []
                    for sale_order_line in sale_order.order_line:
                        invoice_line_vals = {
                            'product_id': sale_order_line.product_id.id,
                            'name': sale_order_line.product_id.name,
                            'quantity': sale_order_line.product_uom_qty,
                            'price_unit': sale_order_line.price_unit,
                            'sale_line_ids': [(6, 0, [sale_order_line.id])],
                        }
                        invoice_lines.append((0, 0, invoice_line_vals))

                    invoice_data = {
                        'move_type': 'out_invoice',
                        'partner_id': partner.id,
                        'invoice_origin': sale_order.name,
                        'invoice_line_ids': invoice_lines,
                        'course': course,
                    }
                    invoice = request.env['account.move'].sudo().create(invoice_data)
                    invoice.action_post()
                    sale_order.write({'invoice_ids': [(4, invoice.id)]})

                    # # Send invoice via email
                    # template_id = 18
                    # email_from = 'upskills@bancom.io'
                    # email_to = partner.email
                    
                    # try:
                    #     template = request.env['mail.template'].sudo().browse(template_id)
                    #     if template:
                    #         email_values = {
                    #             'email_to': email_to,
                    #             'email_from': email_from,
                    #         }
                    #         template.send_mail(invoice.id, force_send=True, email_values=email_values)
                    #     else:
                    #         pass
                    # except Exception as e:
                    #     print(f"Error sending email: {e}")
                                        
                    #returning payment page url for redirection
                    # preview_action = invoice.preview_invoice()
                    # preview_url = preview_action.get('url')

                    existing_link_wizard = request.env['payment.link.wizard'].sudo().search([
                        ('res_model', '=', 'account.move'),
                        ('res_id', '=', invoice.id)
                    ], limit=1)
            
                    if existing_link_wizard:
                        payment_link = existing_link_wizard.link
                    else:
                        # Generate a new payment link
                        payment_link_wizard = request.env['payment.link.wizard'].sudo().create({
                            'res_model': 'account.move',
                            'res_id': invoice.id,
                            'description': invoice.name,
                            'amount': invoice.amount_total,
                            'payment_provider_selection': 'all',
                            'partner_id': invoice.partner_id.id,
                            'currency_id': invoice.currency_id.id,
                        })

                    # body = f"""
                    #     <html>
                    #     <field name="body_html" type="html">
                    #         <table border="0" cellpadding="0" cellspacing="0" style="padding-top: 16px; background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tr><td align="center">
                    #         <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding: 16px; background-color: white; color: #454748; border-collapse:separate;">
                    #         <tbody>
                    #             <!-- HEADER -->
                    #             <tr>
                    #                 <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="middle">
                    #                         <span style="font-size: 12px;">BANCOM</span><br/>
                    #                         <span style="font-size: 12px;">Floor 12th, Tower-1, Artha Sez,</span><br/>
                    #                         <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/><br/>

                    #                         <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Thank you for Applying for the BANCOM Internship Carnival!</span>
                    #                     </td><td valign="middle" align="right">
                    #                         <img src="https://bancom.io/web/image/711-ba907610/BANCOM-header-logo.png" style="padding: 0px; margin: 0px; height: auto; width: 80px;" t-att-alt="object.user_id.company_id.name"/>
                    #                     </td></tr>
                    #                     <tr><td colspan="2" style="text-align:center;">
                    #                     <hr width="100%" style="background-color:rgb(204,20`4,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin:16px 0px 16px 0px;"/>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #         <!-- CONTENT -->
                    #         <tr>
                    #             <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="top" style="font-size: 13px;">
                    #                         <div>
                    #                             Dear <strong>{full_name}</strong>,<br/><br/>

                    #                             Thank you for your interest in the <strong>Bancom Internship Carnival</strong>. We have received your details; our team will review your suitability for the program and will get back to you shortly.<br/><br/>

                    #                             Attached, you will find a <strong>PDF guide</strong> designed to help you <strong>excel</strong> in the course you've chosen. This guide will provide you with valuable insights into the <strong>overall process</strong> and expectations.<br/><br/>

                    #                             Please feel free to share this PDF with your friends and batchmates who might also be interested in participating in this program based on their preferences.<br/><br/>

                    #                             Get a sneak peek of our office culture and hear from past students on YouTube: <a href="https://www.youtube.com/@bancomio">https://www.youtube.com/@bancomio</a> and Instagram: <a href="https://www.instagram.com/bancom.io">https://www.instagram.com/bancom.io</a><br/><br/>

                    #                             Have questions about <strong>Bancom courses</strong> and how they work? Visit our website to learn more: <a href="http://www.bancom.io">www.bancom.io</a> and keep your queries for us.<br/><br/>

                    #                             <t t-out="object.wizard_id.welcome_message or ''">Warm Regards,<br/>Bancom Team<br/></t>
                    #                         </div>
                    #                     </td></tr>
                    #                     <tr><td style="text-align:center;">
                    #                     <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;"/>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #         <!-- FOOTER -->
                    #         <tr>
                    #             <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="middle" align="left">
                    #                         <t t-out="object.user_id.company_id.name or ''">BANCOM</t>
                    #                     </td></tr>
                    #                     <tr><td valign="middle" align="left" style="opacity: 0.7;">
                    #                         <t t-out="object.user_id.company_id.phone or ''">+91 (830) 6723-901</t>
                    #                         <t t-if="object.user_id.company_id.email">
                    #                             | <a t-attf-href="'mailto:%s' % {{ object.user_id.company_id.email }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.email or ''">upskills@bancom.io</a>
                    #                         </t>
                    #                         <t t-if="object.user_id.company_id.website">
                    #                             | <a t-attf-href="'%s' % {{ object.user_id.company_id.website }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.website or ''">https://www.bancom.io</a>
                    #                         </t>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #     </tbody>
                    #     </table>
                    #     </td></tr>
                    #     <!-- POWERED BY -->
                    #     <tr><td align="center" style="min-width: 590px;">
                    #         <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
                    #         <tr><td style="text-align: center; font-size: 13px;">
                    #             Powered by <a target="_blank" href="https://bancom.io" style="color: #875A7B;">Bancom</a>
                    #         </td></tr>
                    #         </table>
                    #     </td></tr>
                    #     </table>
                    #     </field>
                    #     </html>
                    # """

                    # course_to_attachment = {
                    #     'business_analyst_internship': 'Business Analyst - Process flow.pdf',
                    #     'business_management_internship': 'Business Management - Process flow.pdf',
                    #     'digital_marketing_internship': 'Digital Marketing - Process flow.pdf',
                    #     'human_resource_internship': 'Human Resource - Process flow.pdf',
                    #     'it_internship': 'Information Technology - Process flow.pdf',
                    #     'quality_assurance_internship': 'Quality Assurance - Process flow.pdf',
                    # }

                    # normalized_course_name = course.replace(' ', '_').lower()
                    # # Get the corresponding attachment name
                    # attachment_name = course_to_attachment.get(normalized_course_name)
                    
                    # # Initialize attachment variables
                    # attachment_id = None
                    # attachment_content = None
                    
                    # # Retrieve the attachment if it exists
                    # if attachment_name:
                    #     attachment = request.env['ir.attachment'].sudo().search([
                    #         ('name', '=', attachment_name),
                    #         ('res_model', '=', 'crm.lead')
                    #     ], limit=1)
                    #     if attachment:
                    #         attachment_id = attachment.id
                    #         attachment_content = attachment.datas
                    
                    # # Prepare the email dictionary
                    # email_dict = {
                    #     'subject': 'Internship Enrollment Request',
                    #     'body_html': body,
                    #     'email_to': email_id,
                    #     'auto_delete': False,
                    #     'email_from': 'upskills@bancom.io',
                    # }
                    
                    # # Include the attachment if it exists
                    # if attachment_id:
                    #     email_dict['attachment_ids'] = [(0, 0, {
                    #         'name': attachment_name,
                    #         'datas': attachment_content,
                    #         'type': 'binary',
                    #         'mimetype': 'application/pdf'
                    #     })]
                    
                    # mail_id = request.env['mail.mail'].sudo().create(email_dict)
                    # mail_id.sudo().send()

                    # body1 = f"""
                    #     <html>
                    #     <field name="body_html" type="html">
                    #         <table border="0" cellpadding="0" cellspacing="0" style="padding-top: 16px; background-color: #F1F1F1; font-family:Verdana, Arial,sans-serif; color: #454748; width: 100%; border-collapse:separate;"><tr><td align="center">
                    #         <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding: 16px; background-color: white; color: #454748; border-collapse:separate;">
                    #         <tbody>
                    #             <!-- HEADER -->
                    #             <tr>
                    #                 <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="middle">
                    #                         <span style="font-size: 12px;">BANCOM</span><br/>
                    #                         <span style="font-size: 12px;">Floor 12th, Tower-1, Artha Sez,</span><br/>
                    #                         <span style="font-size: 12px;">Tech Zone 4, Near D-Mart,Greater Noida, UP</span><br/><br/>

                    #                         <span style="font-size: 16px; font-weight: 600;" t-out="object.user_id.name or ''">Internship Details Received</span>
                    #                     </td><td valign="middle" align="right">
                    #                         <img src="https://bancom.io/web/image/711-ba907610/BANCOM-header-logo.png" style="padding: 0px; margin: 0px; height: auto; width: 80px;" t-att-alt="object.user_id.company_id.name"/>
                    #                     </td></tr>
                    #                     <tr><td colspan="2" style="text-align:center;">
                    #                     <hr width="100%" style="background-color:rgb(204,20`4,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin:16px 0px 16px 0px;"/>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #         <!-- CONTENT -->
                    #         <tr>
                    #             <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="top" style="font-size: 13px;">
                    #                         <div>

                    #                             Dear Admin,<br/> <br/>

                    #                             Here are the enrollment details of the candidate for Internship:<br><br>

                    #                             Candidate Name: {full_name}<br>
                    #                             College Name: {college_name}<br>
                    #                             Course: {course}<br>
                    #                             Email:  {email_id}<br>
                    #                             Contact Number: {contact_no}<br>
                    #                             message: {message}<br><br>

                    #                             <t t-out="object.wizard_id.welcome_message or ''">Warm Regards,<br>BANCOM Team <br> www.bancom.io</t>
                    #                         </div>
                    #                     </td></tr>
                    #                     <tr><td style="text-align:center;">
                    #                     <hr width="100%" style="background-color:rgb(204,204,204);border:medium none;clear:both;display:block;font-size:0px;min-height:1px;line-height:0; margin: 16px 0px 16px 0px;"/>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #         <!-- FOOTER -->
                    #         <tr>
                    #             <td align="center" style="min-width: 590px;">
                    #                 <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; font-size: 11px; padding: 0px 8px 0px 8px; border-collapse:separate;">
                    #                     <tr><td valign="middle" align="left">
                    #                         <t t-out="object.user_id.company_id.name or ''">BANCOM</t>
                    #                     </td></tr>
                    #                     <tr><td valign="middle" align="left" style="opacity: 0.7;">
                    #                         <t t-out="object.user_id.company_id.phone or ''">+91 (830) 6723-901</t>
                    #                         <t t-if="object.user_id.company_id.email">
                    #                             | <a t-attf-href="'mailto:%s' % {{ object.user_id.company_id.email }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.email or ''">upskills@bancom.io</a>
                    #                         </t>
                    #                         <t t-if="object.user_id.company_id.website">
                    #                             | <a t-attf-href="'%s' % {{ object.user_id.company_id.website }}" style="text-decoration:none; color: #454748;" t-out="object.user_id.company_id.website or ''">https://bancom.io</a>
                    #                         </t>
                    #                     </td></tr>
                    #                 </table>
                    #             </td>
                    #         </tr>
                    #     </tbody>
                    #     </table>
                    #     </td></tr>
                    #     <!-- POWERED BY -->
                    #     <tr><td align="center" style="min-width: 590px;">
                    #         <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: #F1F1F1; color: #454748; padding: 8px; border-collapse:separate;">
                    #         <tr><td style="text-align: center; font-size: 13px;">
                    #             Powered by <a target="_blank" href="https://bancom.io" style="color: #875A7B;">Bancom</a>
                    #         </td></tr>
                    #         </table>
                    #     </td></tr>
                    #     </table>
                    #     </field>
                    #     </html>
                    # """

                    # admin_email_dict = {
                    #             'subject': 'Internship Enrollment Request',
                    #             'body_html': body1,
                    #             'email_to': 'upskills@bancom.io',
                    #             'email_cc': 'manisha@bancom.io,manishagehlot@cloudsciencelabs.com,nitesh@cloudsciencelabs.com,badan@cloudsciencelabs.com',
                    #             'auto_delete': False,
                    #             'email_from': 'upskills@bancom.io',
                    #     }
                    # admin_mail_id = request.env['mail.mail'].sudo().create(admin_email_dict)
                    # admin_mail_id.sudo().send()

                    # Compute the payment link
                    payment_link_wizard._compute_link()
                    # Retrieve the generated payment link
                    payment_link = payment_link_wizard.link
                    return json.dumps({'id':res,'redirect_url': payment_link})

    @http.route('/mail/action/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)    
    def _handle_mail_action(self,**kwargs): 
        res = json.dumps(kwargs)
        return json.dumps({'id':res})
