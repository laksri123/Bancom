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

    @http.route('/internship/enroll/<string:course_name>', auth='public', type='http', website=True)
    def enroll(self, course_name):
        course_dict = {
            'business-analyst-internship': 'Business Analyst Internship',
            'business-management-internship': 'Business Management Internship',
            'digital-marketing-internship': 'Digital Marketing Internship',
            'human-resource-internship': 'Human Resource Internship',
            'it-internship': 'IT Internship',
            'quality-assurance-internship': 'Quality Assurance Internship',
            'bd-internship': 'Business Developemnt Executive Internship',
            'graphics-designer-internship': 'Graphics Designer Internship',
        }

        course_display_name = course_dict.get(course_name, '')  # Default to empty string if not found
        return http.request.render('bancom.internship_website_form', {
            'selected_course': course_display_name
        })

    @http.route('/college-internship/enroll/<string:course_name>', auth='public', type='http', website=True)
    def enroll_college_internship(self, course_name):
        course_dict = {
            'business-analyst-internship': 'Business Analyst Internship',
            'business-management-internship': 'Business Management Internship',
            'digital-marketing-internship': 'Digital Marketing Internship',
            'human-resource-internship': 'Human Resource Internship',
            'it-internship': 'IT Internship',
            'quality-assurance-internship': 'Quality Assurance Internship',
            'bd-internship': 'Business Developemnt Executive Internship',
            'graphics-designer-internship': 'Graphics Designer Internship',
        }

        course_display_name = course_dict.get(course_name, '')  # Default to empty string if not found
        return http.request.render('bancom.internship_website_form', {
            'selected_course': course_display_name,
            'college_internship':True
        })    


    # @http.route('/internship/enroll/business-analyst-internship', auth='public', type='http', website=True)
    # def ba_reg(self):
    #     return http.request.render('bancom.intership_website_form')

    # @http.route('/internship/enroll/business-management-internship', auth='public', type='http', website=True)
    # def bm_reg(self):
    #     return http.request.render('bancom.intership_website_form')

    # @http.route('/internship/enroll/digital-marketing-internship', auth='public', type='http', website=True)
    # def dm_reg(self):
    #     return http.request.render('bancom.intership_website_form')
        
    # @http.route('/internship/enroll/human-resource-internship', auth='public', type='http', website=True)
    # def hr_reg(self):
    #     return http.request.render('bancom.intership_website_form')

    # @http.route('/internship/enroll/it-internship', auth='public', type='http', website=True)
    # def it_reg(self):
    #     selected_course = "IT Internship" 
    #     return http.request.render('bancom.intership_website_form', {'selected_course': selected_course})

    # @http.route('/internship/enroll/quality-assurance-internship', auth='public', type='http', website=True)
    # def qa_reg(self):
    #     return http.request.render('bancom.intership_website_form')



