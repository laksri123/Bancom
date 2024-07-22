from odoo import http
from odoo.http import request

class CustomWebsite(http.Controller):
    @http.route('/internship-thankyou', type='http', auth='public', website=True)
    def custom_page(self, **kwargs):
        return request.render('custom_thankyou.custom_page_template')