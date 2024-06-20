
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

class TermsAndCondition(http.Controller):


    @http.route(['/download/terms/condition/<string:course_name>'], auth='public', type='http', website=True, csrf=False)
    def download_sample_attachment(self, course_name):
            """
            This Method relocates download sample file based on the course name.
            :return: This Method return file download file.
            @author:
            """
            # Mapping dictionary with course name formats
            course_to_attachment = {
                'business_analyst_internship': 'Business Analyst - Process flow.pdf',
                'business_management_internship': 'Business Management - Process flow.pdf',
                'digital_marketing_internship': 'Digital Marketing - Process flow.pdf',
                'human_resource_internship': 'Human Resource - Process flow.pdf',
                'information_technology_internship': 'Information Technology - Process flow.pdf',
                'quality_assurance_internship': 'Quality Assurance - Process flow.pdf',
            }

            # Get the corresponding attachment name
            attachment_name = course_to_attachment.get(course_name)

            if attachment_name:
                attachment = request.env['ir.attachment'].sudo().search([
                    ('name', '=', attachment_name),
                    ('res_model', '=', 'crm.lead')
                ], limit=1)

                if attachment:
                    url = 'https://%s/web/content/%s?download=true' % (request.httprequest.host, attachment.id)
                    # url = '/web/content/%s?download=true' % attachment.id
                    return request.redirect(url)
                else:
                    return request.not_found()
            else:
                return request.not_found()
        