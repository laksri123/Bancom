# -*- coding: utf-8 -*-
{
    'name': 'Project Extension',
    'version': '1.3',
    'website': 'https://www.odoo.com/app/project',
    'category': 'Services/Project',
    'sequence': 45,
    'summary': 'Organize and plan your projects',
    'depends': [
        'project','sales_team','base'
    ],
    'data': [
        'security/security.xml',
        'views/project_new.xml'
    ],
    'demo': [
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
