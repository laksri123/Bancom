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

    def action_cancel_transaction(self):
        for record in self.mapped('transaction_line_ids'):
            record.write({'state': 'cancel'})
            record.trans_id.write({'state': 'cancel'})
        self.write({'state': 'cancel'})
        return True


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