# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api
from odoo.exceptions import UserError

class SessionRegistration(models.Model):
      _name ="session.registration"

      # name = fields.Char(string="Name")

      firstname = fields.Char(string="First Name")
      lastname = fields.Char(string="Last Name")     
      email= fields.Char(string="Email")
      phone_no=fields.Char(string="Phone No")
      session= fields.Char(string="Session")
      session_date= fields.Char(string="Session Date")
      description =fields.Text(string="Message")