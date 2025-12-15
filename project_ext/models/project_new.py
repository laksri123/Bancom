from odoo import models, api,fields,_

class ProjectProject(models.Model):
    _inherit = "project.project"

    type = fields.Selection([
        ('student', 'Student'),
        ('sale', 'Sale'),
    ], string="Type",default=False )

    @api.onchange('type')
    def onchange_type(self):
        self.user_id = False
        user = self.env.user
        domain = {}

        if user.user_type=='manager':
            if self.type == 'sale':
                data = self.env['res.users'].search([('user_type','=','sale')])

                domain['user_id'] = [('id', 'in',  data.ids)]
            elif self.type == 'student':
                data = self.env['res.users'].search([('user_type', '=', 'student')])
                domain['user_id'] = [('id', 'in',  data.ids)]
            else:
                domain['user_id'] = []
        return {'domain': domain}

class ResUsers(models.Model):
    _inherit = 'res.users'

    user_type = fields.Selection([
        ('sale', 'Sale'),
        ('student', 'Student'),
        ('manager', 'Manager'),
    ], string="Type",default=False )




class ProjectTask(models.Model):
    _inherit = 'project.task'


    date = fields.Date(string='Date')
    employee = fields.Many2one('res.users',string='Employee')
    description = fields.Char(string="Description")
    # monthly_resource_planning = fields.Many2one('project.resource.plan',string="Monthy Resource Planning")
    quantity = fields.Float(string='Hours Spent')




