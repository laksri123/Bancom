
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
from werkzeug.utils import redirect

class BetterLuckMessage(http.Controller):

    @http.route('/better-luck/<string:course_name>', auth='public', type='http', website=True, csrf=False)
    def redirect_to_better_luck(self,course_name):
        print("===========course limit page")

        course_dict = {
            'business_analyst_internship': 'Business Analyst Internship',
            'business_management_internship': 'Business Management Internship',
            'digital_marketing_internship': 'Digital Marketing Internship',
            'human_resource_internship': 'Human Resource Internship',
            'it_internship': 'IT Internship',
            'quality_assurance_internship': 'Quality Assurance Internship',
        }

        course = course_dict.get(course_name)
        return http.request.render('bancom.better_luck_next_time', {'course': course})


    @http.route('/enrollment/full', auth='public', type='http', website=True, csrf=False)
    def redirect_to_enrollment_full(self):
        return http.request.render('bancom.enrollment_full_temp')    