
from odoo import models, fields,_

class ElearningCourseAccess(models.Model):
    _name = 'elearning.course.access'
    _description = 'eLearning Course Access Control'

    user_id = fields.Many2one('res.users', string='User', required=True)
    course_ids = fields.Many2many('slide.channel', string='Courses Allowed')


from odoo import models, api

class SlideChannel(models.Model):
    _inherit = 'slide.channel'

    @api.model
    def search(self, args, offset=0, limit=None, order=None, count=False):
        user = self.env.user

        if user.has_group('website_slides.group_website_slides_manager'):
            return super(SlideChannel, self).search(args, offset=offset, limit=limit, order=order, count=count)

        access_records = self.env['elearning.course.access'].search([('user_id', '=', user.id)])
        allowed_course_ids = access_records.mapped('course_ids.id')

        if allowed_course_ids:
            args += [('id', 'in', allowed_course_ids)]
        else:
            args += [('id', '=', 0)]

        return super(SlideChannel, self).search(args, offset=offset, limit=limit, order=order, count=count)

