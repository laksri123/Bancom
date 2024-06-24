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
      
      name = fields.Char(string="Name")
      full_name = fields.Char(string="Full Name")
      college_name= fields.Char(string="College Name")
      address= fields.Char(string="address")
      course= fields.Char(string="Course")
      email= fields.Char(string="Email Id")
      contact_no=fields.Char(string="Contact No")
      message=fields.Text(string="message")
      payments_count = fields.Integer(compute="_compute_payments")
      partner_id = fields.Many2one('res.partner',string="Partner")
      internship_session = fields.Selection([
            ('summer', 'Summer'),
            ('winter', 'Winter')
        ], string='Type', default='summer')

      @api.model
      def create(self, vals):
        seq = self.env["ir.sequence"].next_by_code("student.internship")
        vals["name"] = seq
        return super().create(vals)

      def _compute_payments(self):
         for record in self:
            payment_records = self.env['account.payment'].search_count([('partner_id', '=', self.partner_id.id)])
            record.payments_count = payment_records   

      def action_view_payments(self):
          payments =self.env['account.payment'].search([('partner_id', '=', self.partner_id.id)])
          action = self.env.ref('account.action_account_payments').read()[0]
          action['domain'] = [('id', 'in', payments.ids)]
          return action      
