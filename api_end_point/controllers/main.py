# -*- coding: utf-8 -*-
from odoo import http
import logging
from odoo.http import request, Response
import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()

_logger = logging.getLogger(__name__)


class CRMLeadAPI(http.Controller):

    @http.route('/crm/create_lead', type='json', auth='public', methods=['POST','OPTIONS'], csrf=False)
    def create_lead(self, **kwargs):
        """
        Create CRM Lead + Validate Google reCAPTCHA
        """

        data = request.httprequest.get_json(silent=True) or {}
        print("DATA===================>", data)

        recaptcha_token = data.get("recaptcha_token")
        if not recaptcha_token:
            return {
                "success": False,
                "error": "reCAPTCHA token missing"
            }

        # -----------------------------
        # Verify Recaptcha
        # -----------------------------
        # secret_key = "6LdquaIZAAAAAJN9WQkvsBgsl5FOl8tUM8FAvV7Y"
        # verify_url = "https://www.google.com/recaptcha/api/siteverify"

        secret_key = os.getenv("RECAPTCHA_SECRET")
        verify_url = os.getenv("RECAPTCHA_VERIFY_URL")

        print("secret key========>", secret_key)
        print("url===========>", verify_url)
        payload = {
            "secret": secret_key,
            "response": recaptcha_token
        }

        try:
            print("inside try")
            recaptcha_response = requests.post(verify_url, data=payload, timeout=10)
            print("resp===>", recaptcha_response)
            result = recaptcha_response.json()
            print("result=========>", result)
        except Exception as e:
            print("inside except")
            return {
                "success": False,
                "error": "Could not validate reCAPTCHA"
            }

        if not result.get("success"):
            return {
                "success": False,
                "error": "Invalid reCAPTCHA"
            }

        # -----------------------------
        # Create the Lead
        # -----------------------------
        print('data==============.', data.get('name'))
        print('data==============.', data.get('email_from'))
        print('data==============.', data.get('contact_from'))
        print('data==============.', data.get('course'))
        print('data==============.', data.get('phone'))

        lead = request.env['crm.lead'].sudo().create({
            'name': data.get('name'),
            'contact_name': data.get('contact_name'),
            'email_from': data.get('email_from'),
            'phone': data.get('phone'),
            'type': 'lead',
        })
        print("lead", lead)

        return {
            'success': True,
            'message': f'Lead "{lead.name}" created successfully',
            'lead_id': lead.id
        }


    


        

