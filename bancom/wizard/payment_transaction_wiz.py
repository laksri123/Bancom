# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from datetime import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError


class Transaction_Approve_Cancel(models.TransientModel):
    _name = 'transaction.approve'
    _description = 'Transaction Approve'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(string="Reference #")
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('cancel', 'Cancel'),
        ],
        'State', track_visibility='always', default='draft')

    @api.model
    def default_get(self, fields):
        res = super(Transaction_Approve_Cancel, self).default_get(fields)
        payment_trans = self.env['payment.transaction'].search([('state', 'in', ('draft', 'pending'))])
        update_line = []
        for line in payment_trans:
            update_line.append((0,0,{
                    'trans_id': line.id,
                    'reference': line.reference,
                    'create_date': line.create_date,
                    'provider_id': line.provider_id.id,
                    'partner_id': line.partner_id.id,
                    'partner_name': line.partner_name,
                    'amount': line.amount,
                    'fees':  line.fees,
                    'state': line.state,
                }))
        res.update({'transaction_line_ids': update_line,
                    })
        return res

    @api.model
    def create(self, vals):
        seq = self.env["ir.sequence"].next_by_code("transaction.approve")
        vals["name"] = seq
        return super().create(vals)

    transaction_line_ids = fields.One2many('transaction.approve.line', 'line_id')

    # def action_cancel_transaction(self):
    #     for record in self.mapped('transaction_line_ids'):
    #         record.write({'state': 'cancel'})
    #         record.trans_id.write({'state': 'cancel'})
    #     self.write({'state': 'cancel'})
    #     return True

    def action_cancel_transaction(self):
        # Collect invoices to be processed
        invoices_to_process = self.env['account.move']
        # Iterate through transaction lines and gather related invoices
        for record in self.mapped('transaction_line_ids'):
            if record.select:
                if hasattr(record, 'reference') and record.reference:
                    invoice = self.env['account.move'].search([('name', '=', record.reference.split('-')[0])], limit=1)
                    if invoice:
                        invoices_to_process |= invoice
        # Filter invoices to exclude those with any 'done' transactions
        invoices_to_notify = self.env['account.move']
        for invoice in invoices_to_process:
            transaction_lines = self.env['transaction.approve.line'].search([('line_id', 'in', invoice.ids)])
            if all(line.state != 'done' for line in transaction_lines):
                invoices_to_notify |= invoice
        # Cancel the transactions
        for record in self.mapped('transaction_line_ids'):
            if record.select:
                record.write({'state': 'cancel'})
                record.trans_id.write({'state': 'cancel'})
        self.write({'state': 'cancel'})
        # Send email notifications
        for invoice in invoices_to_notify:
            if invoice.partner_id.email:
                self.send_cancel_notification(invoice)
        return True

    def send_cancel_notification(self,invoice):
        # Ensure partner has an email address
        if not invoice.partner_id.email:
            return

        # Prepare HTML body using Mako templating
        body = f"""
            <html>
            <table border="0" cellpadding="0" cellspacing="0" style="padding-top: 16px; background-color: #F1F1F1; font-family: Verdana, Arial, sans-serif; color: #454748; width: 100%; border-collapse: separate;">
            <tr>
                <td align="center">
                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="padding: 16px; background-color: white; color: #454748; border-collapse: separate;">
                        <tbody>
                            <!-- HEADER -->
                            <tr>
                                <td align="center" style="min-width: 590px;">
                                    <table border="0" cellpadding="0" cellspacing="0" width="590" style="min-width: 590px; background-color: white; padding: 0px 8px 0px 8px; border-collapse: separate;">
                                        <tr>
                                            <td valign="middle">
                                                <span style="font-size: 12px;">BANCOM</span><br/>
                                                <span style="font-size: 12px;">Floor 12th, Tower-1, Artha Sez,</span><br/>
                                                <span style="font-size: 12px;">Tech Zone 4, Near D-Mart, Greater Noida, UP</span><br/><br/>
        
                                                <span style="font-size: 16px; font-weight: 600;">Dear {invoice.partner_id.name or ''},</span><br/><br/>
                                                
                                                We regret to inform you that your payment transaction for the invoice (Ref {invoice.name or 'n/a'}) has been canceled.<br/><br/>
                                                
                                                To ensure that your payment is processed correctly, please follow the instructions below to repay:<br/><br/>
                                            
                                                1. Visit our website and re-submit the internship form again.<br/>
                                                2. Select the option to make a payment and follow the steps to complete the transaction.<br/><br/>
                                                
                                                If you encounter any issues, please contact us at {self.env.user.company_id.email or self.env.user.email}.<br/><br/>
        
                                                Best regards,<br/>
                                                {self.env.user.company_id.name}
                                            </td>
                                            <td valign="middle" align="right" style="display:flex">
                                                <img src="https://bancom.io/web/image/711-ba907610/BANCOM-header-logo.png" style="padding: 0px; margin: 0px; height: auto; width: 80px;" alt="{self.env.user.company_id.name}"/>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td colspan="2" style="text-align:center;">
                                                <hr width="100%" style="background-color:rgb(204, 204, 204); border: medium none; clear: both; display: block; font-size: 0px; min-height: 1px; line-height: 0; margin: 16px 0px 16px 0px;"/>
                                            </td>
                                        </tr>
                                    </table>
                                </td>
                            </tr>

                        </tbody>
                    </table>
                </td>
            </tr>
            </table>
            </html>
        """
        

        # Prepare email values
        email_values = {
            'email_from': 'upskills@bancom.io',
            'email_to': invoice.partner_id.email,
            'subject': f"{self.env.user.company_id.name} Payment Cancellation for Invoice (Ref {invoice.name or 'n/a'})",
            'body_html': body,
            'partner_ids': [(4, invoice.partner_id.id)],  # Notify the partner
            'attachment_ids': [],  # Optional: Attachments IDs if any
        }
        try:
            # Create and send the email using mail.mail model
            mail_id = self.env['mail.mail'].create(email_values)
            mail_id.send()

            self.env.cr.commit()  # Commit transaction
        except Exception as e:
            print(f"Error sending email: {e}")

    


class Transaction_Cancel_line(models.TransientModel):
    _name = 'transaction.approve.line'
    _description = 'Transaction Cancel'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    trans_id = fields.Many2one('payment.transaction', string="Transaction #")
    reference = fields.Char(
        string="Reference", help="The internal reference of the transaction",
        required=True)  # Already has an index from the UNIQUE SQL constraint.
    provider_id = fields.Many2one(
        string="Provider", comodel_name='payment.provider')
    provider_reference = fields.Char(
        string="Provider Reference", help="The provider reference of the transaction",
        )
    state = fields.Selection(
        string="Status",
        selection=[('draft', "Draft"), ('pending', "Pending"), ('authorized', "Authorized"),
                   ('done', "Confirmed"), ('cancel', "Canceled"), ('error', "Error")],
        default='draft', required=True, copy=False, index=True)
    amount = fields.Monetary(
        string="Amount", currency_field='currency_id', required=True)
    currency_id = fields.Many2one(
        string="Currency", comodel_name='res.currency')
    line_id = fields.Many2one('transaction.approve')
    partner_id = fields.Many2one(
        string="Customer", comodel_name='res.partner', required=True,
        ondelete='restrict')
    partner_name = fields.Char(string="Partner Name")
    fees = fields.Monetary(
        string="Fees", currency_field='currency_id',
        help="The fees amount; set by the system as it depends on the provider",)
    select = fields.Boolean(string="Select #")