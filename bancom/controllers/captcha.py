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
import requests 

class ReCaptcha(http.Controller):

    SECRET_KEY = '6LcuxgEqAAAAAKJz57CPXnx7mK4mocqP-JM2YCbo'
    
    @http.route('/mail/action/student_internship', type='http', auth='public', methods=['POST'], csrf=False)
    def verify_recaptcha(self, **post):
        print("captcha method called")
        token = post.get('recaptcha_token')
        print("token",token)
        print("post",post)
        
        response = requests.post('https://www.google.com/recaptcha/api/siteverify', data={
            'secret': self.SECRET_KEY,
            'response': token
        })
        result = response.json()
        print("result=====>",result)
    
        if result['success']:
            # Token is valid, process the form data here
            # Add your form processing logic here
            return json.dumps({'status': 'success', 'message': 'Form submitted successfully'})
        else:
            # Token is invalid, reject the form submission
            return json.dumps({'status': 'error', 'message': 'reCaptcha verification failed'})
