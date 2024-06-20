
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


    @http.route(['/download/terms/condition/<string:model_name>'], auth='public', type='http', website=True, csrf=False)
    def download_sample_attachment(self, kw):
        """
        This Method relocates download sample file.
        :return: This Method return file download file.
        @author: Vijay Dubey (08/04/2024)
        """
        attachment_ba = request.env['ir.attachment'].sudo().search([('name', '=', 'Business Analyst - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        attachment_bm = request.env['ir.attachment'].sudo().search([('name', '=', 'Business Management - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        attachment_dm = request.env['ir.attachment'].sudo().search([('name', '=', 'Digital Marketing - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        attachment_hr = request.env['ir.attachment'].sudo().search([('name', '=', 'Human Resource - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        attachment_it = request.env['ir.attachment'].sudo().search([('name', '=', 'Information Technology - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        attachment_qa = request.env['ir.attachment'].sudo().search([('name', '=', 'Quality Assurance - Process flow.pdf'),
                                                                    ('res_model', '=', 'crm.lead')])
        if attachment_ba:
            # url = '/web/content/%s?download=true' % (attachment_ba.id)
            url = 'https://%s/web/content/%s?download=true' % (request.httprequest.host, attachment_ba.id)
            return redirect(url)
        else:
            print(f"Attachment not found for model: {formatted_model_name}")
            return request.not_found()  
    