# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api, _
from odoo.addons.phone_validation.tools import phone_validation
from odoo.addons.website_crm.controllers import website_form
from urllib.parse import parse_qs
from odoo.http import request
import json
import random
import string
from odoo.exceptions import UserError

class MBA_Internship(models.Model):
      _inherit ="student.internship"