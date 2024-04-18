# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api
from datetime import datetime
from odoo.exceptions import ValidationError, UserError

    
class CrmEmail(models.Model):
    _inherit = 'crm.lead'


    first_name = fields.Char(string="First Name")
    last_name = fields.Char(string="Last Name")
    yop_secondry = fields.Text(string="Year of Passing Secondary State Board")
    yop_sr_secondry = fields.Text(string="Year of Passing Sr. Secondary State Board")
    yop_bachelor = fields.Text(string="Year of Passing Bachelor University")
    yop_master = fields.Text(string="Year of Passing Master University")
    hometown = fields.Text(string='Hometown State/City')
    about_bancom = fields.Text(string="How did you find out about Bancom")
    relevant_skill = fields.Text(string="Relavant Skills")
    already_diploma = fields.Selection([('yes', 'yes'),
                                        ('no', 'no')],
                                        help="Have you already taken IT training diploma previously"
                                             "yes" "no")

    start_training = fields.Selection([('within in 15 days', 'within in 15 days'),
                                       ('within in 30 days', 'within in 30 days'),
                                       ('within in 2 months', 'within in 2 months')],
                                        help="When would you like to start training"
                                             "within in 15 days"
                                             "within in 30 days"
                                             "within in 2 months")