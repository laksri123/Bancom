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
        return http.request.render('bancom.intership_website_form')

    @http.route('/internship/form/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)
    def internship_website_form(self, model_name, **kwargs):
        return  self._handle_internship_form(**kwargs)


    def _handle_internship_form(self,**kwargs):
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
        existing_user = intern_ob.sudo().search([('email', '=', email_id)])
        
        if existing_user: 
           print("existing_user",existing_user) 
           return json.dumps({'error': "User Already exists","duplicate_user":True})

        else:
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
            })  

            #creating sales order against the partner 
            sale_order = sale_order_obj.sudo().create({
                'partner_id': partner.id,
                'order_line': [(0, 0, {
                    'product_id': fee_product.id,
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
            }
    
            invoice = request.env['account.move'].sudo().create(invoice_data)
            invoice.action_post()
            sale_order.write({'invoice_ids': [(4, invoice.id)]})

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


            body = f"""
                <html>
                <body>
                <p style="color:black">Dear {full_name},</p>
                
                <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
                
                <ul style="list-style: none; padding: 0; margin: 0; color:black">
                    <li><b style="color:black">Phone:</b> {contact_no}</li>
                    <li><b style="color:black">Email: {email_id}</b></li>
                    <li><b style="color:black">Course:</b> {course}</li>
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
    

            # Compute the payment link
            payment_link_wizard._compute_link()

            # Retrieve the generated payment link
            payment_link = payment_link_wizard.link
            return json.dumps({'id':res,'redirect_url': payment_link})

    @http.route('/mail/action/<string:model_name>', type='http', auth="public", methods=['POST'], website=True, csrf=False)    
    def _handle_mail_action(self,**kwargs): 
        res = json.dumps(kwargs)
        return json.dumps({'id':res})
  
        # intern_ob = request.env['student.internship']
        # full_name = kwargs.get('full_name')
        # college_name = kwargs.get('college_name')
        # contact_no = kwargs.get('contact_no')
        # email_id = kwargs.get('email_id')
        # course = kwargs.get('course')
        # # address = kwargs.get('address')
        # message = kwargs.get('message')
        # fee_product = request.env['product.template'].sudo().search([('training_product','=',True)],limit=1)
        # partner_obj = request.env['res.partner']
        # sale_order_obj = request.env['sale.order']
        # existing_user = intern_ob.sudo().search([('email', '=', email_id)])
        
        # if existing_user: 
        #    return json.dumps({'error': "User Already exists"})

        # else:   
        #     body = f"""
        #         <html>
        #         <body>
        #         <p style="color:black">Dear {full_name},</p>
                
        #         <p style="color:black">Thank you for registering with us. We have received your application successfully. Below are the details you provided:</p>
                
        #         <ul style="list-style: none; padding: 0; margin: 0; color:black">
        #             <li><b style="color:black">Phone:</b> {contact_no}</li>
        #             <li><b style="color:black">Email: {email_id}</b></li>
        #             <li><b style="color:black">Course:</b> {course}</li>
        #             <li><b style="color:black">Message:</b> {message}</li>
        #         </ul>
                
        #         <p style="color:black">We will review your application and get back to you shortly. If you have any questions or need further assistance, please feel free to contact us.</p>
                
        #         <p style="color:black">Best regards,<br>
        #         Bancom</p>
        #         </body>
        #         </html>
        #         """
        #     email_dict = {
        #                 'subject': 'Bancom Course Enrollment',
        #                 'body_html': body,
        #                 'email_to': email_id,
        #                 'email_cc': 'manishagehlot@cloudsciencelabs.com',
        #                 'auto_delete': False,
        #                 'email_from': 'upskills@bancom.io',
        #         }
        #     mail_id = request.env['mail.mail'].sudo().create(email_dict)
        #     mail_id.sudo().send()


        




