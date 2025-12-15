{
    'name': 'CRM Lead',
    'version': '1.0',
    'author': 'Your Name',
    'category': 'CRM',
    'summary': 'Manage Sales Targets inside CRM',
    'description': 'Module to configure sales targets for sales team members.',
    'depends': ['crm', 'sales_team'],
    'data': [
        'views/menu_item.xml'
       
    ],
'assets': {
    'web.assets_backend': [
        'crm_dashboard/static/src/scss/dashboard.scss',
        'crm_dashboard/static/src/xml/crm_dashboard_template.xml',
        'crm_dashboard/static/src/js/dashboard.js',      
    ],
},
    'installable': True,
    'application': False,
}
