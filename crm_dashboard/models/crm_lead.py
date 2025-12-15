from odoo import models, fields, api
from datetime import datetime, timedelta

class LeadDashboard(models.Model):
    _inherit = 'crm.lead'
    

    @api.model
    def get_dashboard_counts(self, period):
        print("=== Period Received: ===",{period})
        """Return lead counts by stage based on selected period."""
        date_from = datetime.today()
        if period == 'daily':
            date_from -= timedelta(days=1)
        elif period == 'weekly':
            date_from -= timedelta(weeks=1)
        elif period == 'quarterly':
            date_from -= timedelta(days=90)
        elif period == 'halfyearly':
            date_from -= timedelta(days=180)

        stages = self.env['crm.stage'].search([])
        print("stages are=======>", stages)
        data = []
        for stage in stages:
            count = self.search_count([
                ('stage_id', '=', stage.id),
                ('create_date', '>=', date_from)
            ])
            print("count for stage is-->", count)
            data.append({
                'name': stage.name,
                'count': count
            })
        return data
