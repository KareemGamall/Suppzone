{
    'name': 'Supplement Store',
    'version': '1.0',
    'category': 'E-commerce',
    'summary': 'Gym Supplement Management',
    'depends': ['base', 'website', 'website_sale', 'web', 'delivery', 'payment_demo'],
    'data': [
        'security/ir.access.csv',
        'data/shop_categories.xml',
        'data/branding.xml',
        'views/base_menu.xml',
        'views/property_view.xml',
	'views/suppzone_homepage.xml',
	'views/suppzone_categories.xml',
	'views/suppzone_header.xml',
	'views/suppzone_contactus.xml',
	'views/suppzone_footer.xml',
	'views/dashboard_action.xml',
    ],
    'installable': True,
    'assets': {
        'web.assets_frontend': [
            'app_one/static/src/css/website.css',
        ],
        'web.assets_backend': [
            'app_one/static/src/css/property.css',
            'app_one/static/src/components/dashboard/dashboard.js',
            'app_one/static/src/components/dashboard/dashboard.xml',
        ],
    },
    'application': True,
}
