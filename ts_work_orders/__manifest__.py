# -*- coding: utf-8 -*-
{
    'name': "ts_work_orders",
    'summary': "Short (1 phrase/line) summary of the module's purpose",
    'description': """
Long description of module's purpose
    """,
    'author': "Teamup4solutions",
    'website': "https://www.taxdotcom.com",
    'category': 'Uncategorized',
    'version': '19.0.0.1',
    'depends': ['base', 'sale', 'product', 'purchase', 'mail', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/work_branch.xml',
        'views/work_type.xml',
        'views/work_order_section.xml',
        'views/attachment_view.xml',
        'views/res_partner.xml',
        'views/inv_docoment_attachements.xml',
        'views/server_action.xml',
        'views/menu_items.xml',
    ],
}
