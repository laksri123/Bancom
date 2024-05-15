# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api
from odoo.addons.phone_validation.tools import phone_validation
from odoo.addons.website_crm.controllers import website_form
from urllib.parse import parse_qs
from odoo.http import request
import json
import random
import string
from odoo.exceptions import UserError

class Internship(models.Model):
      _name ="student.internship"

      full_name = fields.Char(string="Full Name")
      college_name= fields.Char(string="College Name")
      location= fields.Char(string="Location")
      course= fields.Char(string="Course")
      email= fields.Char(string="Email Id")
      contact_no=fields.Char(string="Contact No")
      message=fields.Text(string="message")

    