from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.ingreso import Ingreso
from src.models.gasto import Gasto
from src.models.categoria import Categoria
from src.models.ahorro import Ahorro
from datetime import datetime, timedelta
from sqlalchemy import func

estadisticas_bp = Blueprint('estadisticas', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@estadisticas_bp.route('/statistics/summary', methods=['GET'])
def get_summary():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Calculate current month period (from 10th to 9th of next month)
    today = datetime.now()
    if today.day >= 10:
        start_date = datetime(today.year, today.month, 10)
        if today.month == 12:
            end_date = datetime(today.year + 1, 1, 9, 23, 59, 59)
        else:
            end_date = datetime(today.year, today.month + 1, 9, 23, 59, 59)
    else:
        if today.month == 1:
            start_date = datetime(today.year - 1, 12, 10)
        else:
            start_date = datetime(today.year, today.month - 1, 10)
        end_date = datetime(today.year, today.month, 9, 23, 59, 59)
    
    # Calculate totals for current period
    ingresos_totales = db.session.query(func.sum(Ingreso.monto)).filter(
        Ingreso.id_usuario == user_id,
        Ingreso.fecha >= start_date,
        Ingreso.fecha <= end_date
    ).scalar() or 0.0
    
    gastos_fijos_totales = db.session.query(func.sum(Gasto.monto_real)).filter(
        Gasto.id_usuario == user_id,
        Gasto.tipo_gasto == 'fijo',
        Gasto.fecha >= start_date,
        Gasto.fecha <= end_date
    ).scalar() or 0.0
    
    gastos_variables_totales = db.session.query(func.sum(Gasto.monto_real)).filter(
        Gasto.id_usuario == user_id,
        Gasto.tipo_gasto == 'variable',
        Gasto.fecha >= start_date,
        Gasto.fecha <= end_date
    ).scalar() or 0.0
    
    gastos_totales = gastos_fijos_totales + gastos_variables_totales
    saldo_actual = ingresos_totales - gastos_totales
    
    # Get total savings
    total_ahorros = db.session.query(func.sum(Ahorro.monto)).filter(
        Ahorro.id_usuario == user_id
    ).scalar() or 0.0
    
    return jsonify({
        'current_period': {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat()
        },
        'ingresos_totales': ingresos_totales,
        'gastos_fijos_totales': gastos_fijos_totales,
        'gastos_variables_totales': gastos_variables_totales,
        'gastos_totales': gastos_totales,
        'saldo_actual': saldo_actual,
        'total_ahorros': total_ahorros
    }), 200

@estadisticas_bp.route('/statistics/categories', methods=['GET'])
def get_categories_stats():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Calculate current month period
    today = datetime.now()
    if today.day >= 10:
        start_date = datetime(today.year, today.month, 10)
        if today.month == 12:
            end_date = datetime(today.year + 1, 1, 9, 23, 59, 59)
        else:
            end_date = datetime(today.year, today.month + 1, 9, 23, 59, 59)
    else:
        if today.month == 1:
            start_date = datetime(today.year - 1, 12, 10)
        else:
            start_date = datetime(today.year, today.month - 1, 10)
        end_date = datetime(today.year, today.month, 9, 23, 59, 59)
    
    # Get expenses by category
    gastos_por_categoria = db.session.query(
        Categoria.nombre,
        Categoria.tipo,
        func.sum(Gasto.monto_real).label('total')
    ).join(Gasto, Categoria.id == Gasto.id_categoria).filter(
        Gasto.id_usuario == user_id,
        Gasto.fecha >= start_date,
        Gasto.fecha <= end_date
    ).group_by(Categoria.id, Categoria.nombre, Categoria.tipo).all()
    
    # Get incomes by category
    ingresos_por_categoria = db.session.query(
        Categoria.nombre,
        func.sum(Ingreso.monto).label('total')
    ).join(Ingreso, Categoria.id == Ingreso.id_categoria).filter(
        Ingreso.id_usuario == user_id,
        Ingreso.fecha >= start_date,
        Ingreso.fecha <= end_date
    ).group_by(Categoria.id, Categoria.nombre).all()
    
    return jsonify({
        'gastos_por_categoria': [
            {
                'categoria': gasto.nombre,
                'tipo': gasto.tipo,
                'total': float(gasto.total)
            } for gasto in gastos_por_categoria
        ],
        'ingresos_por_categoria': [
            {
                'categoria': ingreso.nombre,
                'total': float(ingreso.total)
            } for ingreso in ingresos_por_categoria
        ]
    }), 200

