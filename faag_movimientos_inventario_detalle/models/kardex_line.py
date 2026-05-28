# -*- coding: utf-8 -*-
from odoo import models, fields

class KardexLine(models.TransientModel):
    _name = 'kardex.line'
    _description = 'Lineas de Kardex para Vista en Pantalla'

    fecha = fields.Datetime(string="Fecha")
    ubicacion_nombre = fields.Char(string="Ubicación")
    documento = fields.Char(string="Documento")
    contacto = fields.Char(string="Contacto")
    tipo = fields.Char(string="Tipo")
    uom = fields.Char(string="UOM")
    lotes = fields.Char(string="Lotes")
    entradas = fields.Float(string="Entradas", digits='Product Unit of Measure')
    salidas = fields.Float(string="Salidas", digits='Product Unit of Measure')
    final_qty = fields.Float(string="Final", digits='Product Unit of Measure')
    costo = fields.Float(string="Costo", digits='Product Price')
    total = fields.Float(string="Total", digits='Product Price')




