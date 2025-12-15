# -*- coding: utf-8 -*-
{
    'name': 'eLearning Custom',
    'version': '2.6',
    'sequence': 125,
    'summary': 'Manage and publish an eLearning platform',
    'author': 'Cloud Science Labs',
    'company': 'Cloud Science Labs',
    'maintainer': 'Cloud Science Labs',
    'website': 'https://cloudsciencelabs.com',  # better to use a proper URL, not a local path
    'description': """
Create Online Courses
=====================

Featuring:
 * Integrated course and lesson management
 * Fullscreen navigation
 * Support for YouTube videos, Google Documents, PDFs, images, and articles
 * Test knowledge with quizzes
 * Filters and tags
 * Statistics and insights
""",
    'depends': [
        'hr_expense',
        'portal_rating',
        'website',
        'website_mail',
        'website_profile',
        'website_slides',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/e_learning.xml',
        'views/menuitems.xml',

    ],
    'demo': [],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
