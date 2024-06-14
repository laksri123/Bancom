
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

class TermsAndCondition(http.Controller):

    @http.route(['/terms/condition/<string:model_name>'], auth='public', type='http', website=True, csrf=False)
    def terms_and_condition(self, model_name, **kwargs):
        # Pass kwargs to the template rendering context
        return   http.request.render('bancom.terms_and_condition', {
            'kwargs': kwargs
        })