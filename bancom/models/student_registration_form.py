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

class Registration(models.Model):
      _name ="student.registration"

      student_qualification_ids= fields.One2many('student.qualification', 'qualification_details_id')

      name = fields.Char(string="Name")

      upload_img = fields.Binary(string="Upload Image")
      first_name = fields.Char(string="First Name")
      last_name = fields.Char(string="Last Name")

      father_name = fields.Char(string="Father Name")
      mother_name = fields.Char(string="Mother Name")
      gender = fields.Selection([('male', 'male'),
                                        ('female', 'female')],
                                        help="Gender"
                                             "male" "female")
      dob= fields.Date(string="Date Of Birth")
      course_name= fields.Char(string="Course Name")
      phone_no=fields.Char(string="Contact No")
      permanent_address =fields.Text(string="Permanent Address")
      current_address =fields.Text(string="Current Address")
      city= fields.Char(string="City")
      state= fields.Char(string="State")
      district= fields.Char(string="District")
      aadhar= fields.Char(string="Aadhar Card No")
      experience= fields.Char(string="Experience in Years (if any):")
      college_name= fields.Char(string="Collage Name")
      subject = fields.Char(string="Subject")
      yop = fields.Char(string="Year of Passing")
      percentage= fields.Float(string="Percentage")
      schedule_exam_date= fields.Datetime(string="Schedule Exam Date")

      registration_status = fields.Selection([
        ('draft', 'Draft'),
        ('schedule_candidate_exam', 'Schedule Candidate Exam'),
    ], string='Registration Status', default='draft')

      @api.model
      def create(self, vals):
        seq = self.env["ir.sequence"].next_by_code("student.registration")
        vals["name"] = seq
        return super().create(vals)
      

class Qualification(models.Model):
    _name= "student.qualification"

    qualification_details_id = fields.Many2one('student.registration')
    college_name= fields.Char(string="Collage Name")
    subject = fields.Char(string="Subject")
    yop = fields.Char(string="Year of Passing")
    percentage= fields.Float(string="Percentage")
    
    # experience= fields.Char(string="Experience in Years(if any):")