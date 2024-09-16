# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
{
    'name': "Bancom MBA Internship",
    'description': """
        This Module lets us to enroll MBA courses in Bancom Website
    """,
    'summary': """Catch Weight Management In Manufacturing Module""",
    'version': '16.0.1.0.0',
    'author': 'Cloud Science Labs',
    'company': 'Cloud Science Labs',
    'maintainer': 'Cloud Science Labs',
    'website': 'https://www.cloudsciencelabs.com/',
    'category': 'Email',
    'depends': ['base', 'crm'],
    'data': [
        'views/mba_internship_form.xml', 
    ],
    'assets': {
        # 'web.assets_frontend': [
        #     'bancom/static/src/scss/custom_responsive.css',
        #     'bancom/static/src/scss/better_luck.css',
        #     'bancom/static/src/scss/loader.css',
        #     'bancom/static/src/scss/custom_payment_msg.css',
        #     'bancom/static/src/js/internship_form.js',
        #     'bancom/static/src/js/terms_and_cond.js', 
        # ],
    },
    'license': 'AGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
