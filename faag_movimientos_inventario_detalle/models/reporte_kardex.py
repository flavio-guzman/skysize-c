# -*- coding: utf-8 -*-
from odoo import api, models, fields
import datetime

class ReporteKardex(models.AbstractModel):
    _name = 'report.kardex.reporte_kardex'
    _description = 'Logica para el reporte de Kardex (Compatible con Community)'

    def inicial(self, fecha_desde, producto_id, ubicacion_id):
        sql_query = """
            SELECT sum(qty_in) - sum(qty_out) as total
            FROM (
                SELECT sum(quantity) as qty_in, 0 as qty_out FROM stock_move_line
                WHERE state = 'done' AND product_id = %s AND location_dest_id = %s AND date < %s
                UNION
                SELECT 0 as qty_in, sum(quantity) as qty_out FROM stock_move_line
                WHERE state = 'done' AND product_id = %s AND location_id = %s AND date < %s
            ) as movimientos
        """
        self.env.cr.execute(sql_query, (producto_id, ubicacion_id, fecha_desde, producto_id, ubicacion_id, fecha_desde))
        resultado = self.env.cr.fetchone()
        return resultado[0] if resultado and resultado[0] is not None else 0

    def lineas(self, fecha_desde, fecha_hasta, producto_id, ubicacion_id):
        producto = self.env['product.product'].browse(producto_id)
        ubicacion = self.env['stock.location'].browse(ubicacion_id)
        saldo = self.inicial(fecha_desde, producto_id, ubicacion_id)
        
        lineas_datos = []
        costo_producto = producto.standard_price 
        ubicacion_nombre = ubicacion.display_name

        # La línea de SALDO INICIAL mostrará el saldo inicial en la columna "Final"
        lineas_datos.append({
            'fecha': fecha_desde,
            'ubicacion_nombre': ubicacion_nombre,
            'documento': 'SALDO INICIAL', 
            'contacto': '', 
            'tipo': '',
            'uom': producto.uom_id.name, 
            'lotes': '', 
            'entradas': 0,
            'salidas': 0,
            'final_qty': saldo, 
            'costo': costo_producto,
            'total': costo_producto * saldo,
        })
        
        movimientos = self.env['stock.move.line'].search([
            ('product_id','=',producto.id), 
            ('state','=','done'),
            ('date','>=',fecha_desde), 
            ('date','<=',fecha_hasta), 
            '|', 
            ('location_id','=',ubicacion.id), 
            ('location_dest_id','=',ubicacion.id)
        ], order='date')

        for m in movimientos:
            cantidad_entrada = m.quantity if m.location_dest_id.id == ubicacion.id else 0
            cantidad_salida = m.quantity if m.location_id.id == ubicacion.id else 0
            
            # Mantenemos el cálculo del saldo para la columna "Total", como pediste
            saldo += cantidad_entrada - cantidad_salida
            
            # --- INICIO DEL CAMBIO SOLICITADO ---
            # Calculamos el movimiento neto para la columna "Final"
            # Será positivo para entradas y negativo para salidas
            movimiento_neto = cantidad_entrada - cantidad_salida
            # --- FIN DEL CAMBIO SOLICITADO ---

            lineas_datos.append({
                'fecha': m.date,
                'documento': m.picking_id.name if m.picking_id else m.reference,
                'ubicacion_nombre': ubicacion_nombre,
                'contacto': m.picking_id.partner_id.name if m.picking_id and m.picking_id.partner_id else '-',
                'tipo': 'Ingreso' if cantidad_entrada > 0 else 'Salida',
                'uom': m.product_uom_id.name,
                'lotes': m.lot_id.name if m.lot_id else '',
                'entradas': cantidad_entrada,
                'salidas': cantidad_salida,
                'final_qty': movimiento_neto, # <-- CAMBIO: Muestra el movimiento neto en lugar del saldo acumulado
                'costo': costo_producto,
                'total': costo_producto * saldo, # <-- SIN CAMBIOS: Sigue usando el saldo acumulado
            })

        return lineas_datos

    @api.model
    def _get_report_values(self, docids, data=None):
        model = self.env.context.get('active_model')
        docs = self.env[model].browse(self.env.context.get('active_ids', []))
        return {
            'doc_ids': self.ids, 
            'doc_model': model, 
            'data': data['form'], 
            'docs': docs,
            'lineas': self.lineas,
            'mostrar_costo': True,
        }
