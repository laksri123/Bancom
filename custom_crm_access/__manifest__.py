{
    'name': 'CRM Lead Access',
    'version': '1.0',
    'author': 'Your Name',
    'category': 'CRM',
    'summary': 'Manage Sales Targets inside CRM',
    'description': 'Module to configure sales targets for sales team members.',
    'depends': ['crm', 'sales_team'],
    'data': [
        'security/crm_lead_rules.xml',
       
    ],
'assets': {
    
},
    'installable': True,
    'application': False,
}
