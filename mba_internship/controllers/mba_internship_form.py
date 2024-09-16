# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.bancom.io/)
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

class InternshipForm(http.Controller):

    @http.route('/mba-internship/<string:course_name>', auth='public', type='http', website=True)
    def enroll(self, course_name):
        course_dict = {
            'business-development-representative-internship': 'Business Development Representative Internship',
            'sales-development-representative-internship': 'Sales Development Representative Internship',
            'account-executive-internship': 'Account Executive Internship',
            'business-development-executive-internship': 'Business Development Executive Internship',
            'mba-sales-it': 'MBA Sales IT'
        }

        course_display_name = course_dict.get(course_name, '')  # Default to empty string if not found
        return http.request.render('mba_internship.mba_internship_website_form', {
            'selected_course': course_display_name
        })