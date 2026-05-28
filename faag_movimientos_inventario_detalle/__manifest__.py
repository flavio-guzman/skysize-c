# -*- encoding: utf-8 -*-
{
    'name': 'Kardex Valorizado en Pantalla',
    'version': '17.0.1.0.1',
    'category': 'Inventory/Inventory',
    'summary': 'Reporte de Kardex valorizado con vista en pantalla.',
    'author': 'aquíH - mejorado por Flavio Agustin',
    'website': 'http://www.aquih.com/',
    'license': 'LGPL-3',
    'depends': [
        'stock_account'
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/kardex_views.xml',
        'views/asistente_kardex_views.xml',
    ],
    'installable': True,
}
