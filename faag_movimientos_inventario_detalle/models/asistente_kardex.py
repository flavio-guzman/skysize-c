# -*- coding: utf-8 -*-
from odoo import models, fields, api

class AsistenteKardex(models.TransientModel):
    _name = 'kardex.asistente_kardex'
    _description = 'Asistente para reporte de Kardex'

    ubicacion_ids = fields.Many2many("stock.location", string="Ubicaciones", required=True)
    producto_ids = fields.Many2many("product.product", string="Productos", required=True)
    fecha_desde = fields.Datetime(string="Fecha Inicial", required=True, default=fields.Datetime.now)
    fecha_hasta = fields.Datetime(string="Fecha Final", required=True, default=fields.Datetime.now)

    def ver_en_pantalla(self):
        self.ensure_one()
        KardexLine = self.env['kardex.line']
        
        # Limpiamos las líneas anteriores para no mezclar resultados
        KardexLine.search([('create_uid', '=', self.env.uid)]).unlink()

        # Obtenemos y creamos las nuevas líneas
        for ubicacion in self.ubicacion_ids:
            for producto in self.producto_ids:
                lineas_vals = self.env['report.kardex.reporte_kardex'].lineas(
                    self.fecha_desde, self.fecha_hasta, producto.id, ubicacion.id
                )
                if lineas_vals:
                    KardexLine.create(lineas_vals)

        # Devolvemos la acción para abrir la vista de lista
        return {
            'name': 'Reporte de Kardex',
            'type': 'ir.actions.act_window',
            'res_model': 'kardex.line',
            'view_mode': 'list', # Buena práctica: especificar 'list' aquí también
            'view_id': self.env.ref('faag_movimientos_inventario_detalle.view_kardex_line_list').id,
            'target': 'current',
            'domain': [('create_uid', '=', self.env.uid)],
        }
