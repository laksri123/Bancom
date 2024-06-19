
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
from odoo.http import request, Response
from odoo.tools import plaintext2html
from odoo.addons.base.models.ir_qweb_fields import nl2br
from odoo.exceptions import AccessDenied, ValidationError, UserError
from odoo.tools.misc import hmac, consteq
from werkzeug.utils import redirect

class TermsAndCondition(http.Controller):


    # @http.route(['/download/terms/condition/<string:model_name>'], auth='public', type='http', website=True, csrf=False)
    # def download_sample_attachment(self):
    #     print("pdf controller called")
    #     """
    #     This Method relocates download sample file.
    #     :return: This Method return file download file.
    #     @author: Vijay Dubey (08/04/2024)
    #     """
    #     attachment = request.env['ir.attachment'].sudo().search([('name', '=', 'Bancom.pdf'),
    #                                                              ('res_model', '=', 'crm.lead')])

    #     if attachment:
    #         url = '/web/content/%s?download=true' % (attachment.id)
    #         # url = 'https://%s/web/content/%s?download=true' % (request.httprequest.host, attachment.id)

    #         return redirect(url)
    #     else:
    #         print(f"Attachment not found for model: {formatted_model_name}")
    #         return request.not_found()  


    @http.route(['/download/terms/condition/<string:model_name>'], auth='public', type='http', website=True, csrf=False)
    def download_sample_attachment(self, model_name):
        attachment = request.env['ir.attachment'].sudo().search([('name', '=', 'Bancom.pdf'), ('res_model', '=', 'crm.lead')], limit=1)
        if attachment:
            pdf_content = base64.b64decode(attachment.datas)
            pdf_name = attachment.name
    
            headers = [
                ('Content-Type', 'application/pdf'),
                ('Content-Disposition', f'inline; filename={pdf_name}')
            ]
    
            return request.make_response(pdf_content, headers)
        else:
            return request.not_found()
         
    

