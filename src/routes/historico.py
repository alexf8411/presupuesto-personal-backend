from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.historico_mensual import HistoricoMensual
from src.models.ingreso import Ingreso
from src.models.gasto import Gasto
from src.models.ahorro import Ahorro
from datetime import datetime, timedelta
from sqlalchemy import func

historico_bp = Blueprint('historico', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@historico_bp.route('/monthly-history', methods=['GET'])
def get_monthly_history():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    history = HistoricoMensual.query.filter_by(id_usuario=user_id).order_by(HistoricoMensual.mes_anio.desc()).all()
    return jsonify({'history': [record.to_dict() for record in history]}), 200

@historico_bp.route('/monthly-history/reset', methods=['POST'])
def reset_monthly():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Calculate current month period (from 10th to 9th of next month)
    today = datetime.now()
    if today.day >= 10:
        # Current period: 10th of this month to 9th of next month
        start_date = datetime(today.year, today.month, 10)
        if today.month == 12:
            end_date = datetime(today.year + 1, 1, 9, 23, 59, 59)
        else:
            end_date = datetime(today.year, today.month + 1, 9, 23, 59, 59)
        mes_anio = f"{today.year}-{today.month:02d}"
    else:
        # Current period: 10th of last month to 9th of this month
        if today.month == 1:
            start_date = datetime(today.year - 1, 12, 10)
            mes_anio = f"{today.year - 1}-12"
        else:
            start_date = datetime(today.year, today.month - 1, 10)
            mes_anio = f"{today.year}-{today.month - 1:02d}"
        end_date = datetime(today.year, today.month, 9, 23, 59, 59)
    
    # Check if this month has already been closed
    existing_record = HistoricoMensual.query.filter_by(id_usuario=user_id, mes_anio=mes_anio).first()
    if existing_record:
        return jsonify({'error': 'This month has already been closed'}), 400
    
    # Calculate totals for the period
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
    
    saldo_final = ingresos_totales - gastos_fijos_totales - gastos_variables_totales
    ahorro_generado = max(0, saldo_final)  # Only positive balance goes to savings
    
    # Create historical record
    historical_record = HistoricoMensual(
        id_usuario=user_id,
        mes_anio=mes_anio,
        ingresos_totales=ingresos_totales,
        gastos_fijos_totales=gastos_fijos_totales,
        gastos_variables_totales=gastos_variables_totales,
        ahorro_generado=ahorro_generado,
        saldo_final=saldo_final,
        fecha_cierre=datetime.utcnow()
    )
    
    try:
        db.session.add(historical_record)
        
        # If there's a positive balance, add it to savings
        if ahorro_generado > 0:
            new_saving = Ahorro(
                id_usuario=user_id,
                monto=ahorro_generado,
                origen='sobrante_mensual',
                fecha=datetime.utcnow()
            )
            db.session.add(new_saving)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Monthly reset completed successfully',
            'historical_record': historical_record.to_dict(),
            'savings_added': ahorro_generado
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to reset monthly data'}), 500

