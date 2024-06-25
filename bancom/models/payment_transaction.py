    
from odoo import models, fields, api

class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'
    _description = 'Payment Transaction'

    # def action_mark_payment_done(self):
    #     self.write({'state': 'done'})
    #     self.send_payment_confirmation_email()

    # def send_payment_confirmation_email(self):
    #     template_id = self.env.ref('your_module.course_payment_confirmation_email_template').id
    #     template = self.env['mail.template'].browse(template_id)
    #     template.send_mail(self.id, force_send=True)