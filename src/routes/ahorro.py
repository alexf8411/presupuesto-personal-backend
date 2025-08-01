from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.ahorro import Ahorro
from datetime import datetime

ahorro_bp = Blueprint('ahorro', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@ahorro_bp.route('/savings', methods=['GET'])
def get_savings():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    savings = Ahorro.query.filter_by(id_usuario=user_id).all()
    total_savings = sum(saving.monto for saving in savings)
    
    return jsonify({
        'savings': [saving.to_dict() for saving in savings],
        'total_savings': total_savings
    }), 200

@ahorro_bp.route('/savings', methods=['POST'])
def create_saving():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    monto = data.get('monto')
    origen = data.get('origen', 'manual')
    fecha_str = data.get('fecha')
    
    if not monto:
        return jsonify({'error': 'Amount is required'}), 400
    
    if origen not in ['sobrante_mensual', 'manual']:
        return jsonify({'error': 'Invalid origin'}), 400
    
    fecha = datetime.utcnow()
    if fecha_str:
        try:
            fecha = datetime.fromisoformat(fecha_str.replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    new_saving = Ahorro(
        id_usuario=user_id,
        monto=monto,
        origen=origen,
        fecha=fecha
    )
    
    try:
        db.session.add(new_saving)
        db.session.commit()
        return jsonify({'message': 'Saving created successfully', 'saving': new_saving.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create saving'}), 500

@ahorro_bp.route('/savings/<int:saving_id>', methods=['DELETE'])
def delete_saving(saving_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    saving = Ahorro.query.filter_by(id=saving_id, id_usuario=user_id).first()
    if not saving:
        return jsonify({'error': 'Saving not found'}), 404
    
    try:
        db.session.delete(saving)
        db.session.commit()
        return jsonify({'message': 'Saving deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete saving'}), 500

