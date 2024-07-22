# __manifest__.py
{
    'name': 'Custom Website',
    'description': 'A module to add custom website pages',
    'version': '1.0',
    'author': 'Bancom',
    'depends': ['base', 'crm'],
    'data': [
        'views/custom_page_template.xml',
    ],
    'installable': True,
    'application': True,
}