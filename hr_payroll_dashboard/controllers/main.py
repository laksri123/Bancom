from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.main import Home

class Home_inherit(Home):

    def _login_redirect(self, uid, redirect=None):
        return '/auto_checkin'
    
    
class AutoAttendanceController(http.Controller):

    @http.route('/auto_checkin', auth='user')
    def auto_checkin(self):
        request.env['hr.employee'].sudo.auto_checkin_on_login()

        return request.redirect('/web')


    