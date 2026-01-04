{
    'name': 'Master Approval Actions (Migration)',
    'version': '1.0',
    'category': 'Administration',
    'summary': 'Add Server Actions to massively Approve & Confirm POs and Bills via Action Menu.',
    'author': 'DPS-2025',
    'depends': ['base', 'purchase', 'account', 'approval_rules'],
    'data': [
        'views/master_action_views.xml',
    ],
    'installable': True,
    'application': False,
}