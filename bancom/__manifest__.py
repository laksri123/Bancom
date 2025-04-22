# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2012 (https://www.cloudsciencelabs.com/)
#
##############################################################################
{
    'name': "Bancom Email",
    'description': """
        This Module lets us to enable Catch Weight Management System in 
    Manufacturing Module
    """,
    'summary': """Catch Weight Management In Manufacturing Module""",
    'version': '16.0.1.0.0',
    'author': 'Cloud Science Labs',
    'company': 'Cloud Science Labs',
    'maintainer': 'Cloud Science Labs',
    'website': '/workspace/Odoo16/custom_addons/bancom/',
    'category': 'Email',
    'depends': ['base', 'crm'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'wizard/send_exam_notification.xml',
        'wizard/payment_transaction.xml',
        'wizard/joining_email_wizard.xml',
        'wizard/lead_creation_wiz.xml',
        'views/crm_lead_views.xml',
        # 'views/website_form.xml',  
        'views/registration_button.xml', 
        'views/registration_form.xml',
        'views/candidate_registration_form.xml',
        'views/intership_form.xml',
        'views/student_form.xml',
        'views/terms_and_cond.xml',
        'views/payment_success_mail.xml',
        'views/payment_cancel_mail.xml',
        'views/better_luck_next_time.xml',
        'views/enrollment_full.xml',
        'views/session_registration_form.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'bancom/static/src/scss/custom_responsive.css',
            'bancom/static/src/scss/better_luck.css',
            'bancom/static/src/scss/loader.css',
            'bancom/static/src/scss/custom_payment_msg.css',
            'bancom/static/src/js/internship_form.js',
            'bancom/static/src/js/terms_and_cond.js',
            #'bancom/static/src/js/session_reg.js', 
        ],
    },
    'license': 'AGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
