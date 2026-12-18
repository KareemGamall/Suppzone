{
    'name': 'Supplement Store',
    'version': '1.0',
    'category': 'E-commerce',
    'summary': 'Gym Supplement Management',
    'depends': ['base', 'website', 'web'],
    'data': [
        'security/ir.access.csv',
        'views/base_menu.xml',
        'views/property_view.xml',
	'views/suppzone_homepage.xml',
	'views/dashboard_action.xml',
    ],
    'installable': True,
	'assets': {
    'web.assets_backend': [
        'app_one/static/src/css/property.css',
	'app_one/static/src/components/dashboard/dashboard.js',
	'app_one/static/src/components/dashboard/dashboard.xml',
    ],
},
    'application': True,
}
