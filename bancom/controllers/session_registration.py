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
from datetime import datetime

class SessionRegistration(http.Controller):
    @http.route('/session/offline/<string:date>', auth='public', type='http', website=True)
    def offline_session_reg(self, date):
        formatted_date = self.format_date(date)
        return http.request.render('bancom.Session_form_template', {
            'date': formatted_date,
            'session':"Offline"
        })

    @http.route('/session/online/<string:date>', auth='public', type='http', website=True)
    def online_session_reg(self, date):
        formatted_date = self.format_date(date)
        return http.request.render('bancom.Session_form_template', {
            'date': formatted_date,
            'session':"Online"
        })

    def format_date(self, date_str):
        try:
            # First, try parsing with abbreviated month names
            date_obj = datetime.strptime(date_str, "%d-%b-%Y")
        except ValueError:
            try:
                # If it fails, try parsing with full month names
                date_obj = datetime.strptime(date_str, "%d-%B-%Y")
            except ValueError:
                # Return the original date string if parsing fails
                return date_str
        # Format the date to "10 November 2025"
        return date_obj.strftime("%d %B %Y")

    # @http.route('/submit-session-reg', auth='public', type='http', methods=['POST'], website=True, csrf=False)
    # def handle_session_registration_form(self,**kwargs):

    #     res = json.dumps(kwargs)
    #     session_ob = request.env['session.registration']
        
    #     first_name = kwargs.get('firstname')
    #     last_name = kwargs.get('lastname')        
    #     email_id = kwargs.get('email')
    #     email_id = kwargs.get('email').lower() if kwargs.get('email') else None
    #     phone_no = kwargs.get('phone_no')
    #     description = kwargs.get('description')        
    #     session = kwargs.get('session')
    #     session_date = kwargs.get('session_date')
        
    #     existing_user = session_ob.sudo().search([('email', '=', email_id)])
    #     if existing_user:
    #        return json.dumps({
    #                'error': "You are already registered with this email.",
    #                'error_title': "Already Registered",
    #                'duplicate_user': True
    #                             })  
    #     else:
    #         #creating session record 
    #         sessionrg = session_ob.sudo().create({
    #             'firstname': first_name,
    #             'lastname': last_name,
    #             'phone_no': phone_no,
    #             'email': email_id, 
    #             'session': session,
    #             'session_date': session_date,
    #             'description':description
    #         }) 
    #         # return  request.redirect("/contactus-thank-you")
    #         return json.dumps({
    #         'success': True,
    #         'redirect_url': '/contactus-thank-you'
    #         })


    @http.route('/submit-session-reg', auth='public', type='http', methods=['POST'], website=True, csrf=False)
    def handle_session_registration_form(self,**kwargs):
        res = json.dumps(kwargs)
        session_ob = request.env['crm.lead']
        first_name = kwargs.get('firstname')
        last_name = kwargs.get('lastname')
        email_id = kwargs.get('email')
        email_id = kwargs.get('email').lower() if kwargs.get('email') else None
        phone_no = kwargs.get('phone_no')
        description = kwargs.get('description')        
        session = kwargs.get('session')
        session_date = kwargs.get('session_date')
        
        existing_user = session_ob.sudo().search([('email_from', '=', email_id)])
        if existing_user:
           return json.dumps({
                   'error': "You are already registered with this email.",
                   'error_title': "Already Registered",
                   'duplicate_user': True
                                })  
        else:
            #creating session record 
            sessionrg = session_ob.sudo().create({
                'name': 'Lead for ' + first_name + last_name,
                'first_name': first_name,
                'last_name': last_name,
                'contact_name': first_name + last_name,
                'phone': phone_no,
                'email_from': email_id,
                'session': 'online' if session == 'Online' else 'offline',
                'session_date': session_date,
                'description': description,
                'form_type': 'session_registration_form',
            })
            return  request.redirect("/contactus-thank-you")
            # return json.dumps({
            #     'success': True,
            #     'redirect_url': '/contactus-thank-you'
            # })
