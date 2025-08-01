from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.ingreso import Ingreso
from datetime import datetime

ingreso_bp = Blueprint('ingreso', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@ingreso_bp.route('/incomes', methods=['GET'])
def get_incomes():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    incomes = Ingreso.query.filter_by(id_usuario=user_id).all()
    return jsonify({'incomes': [income.to_dict() for income in incomes]}), 200

@ingreso_bp.route('/incomes', methods=['POST'])
def create_income():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    id_categoria = data.get('id_categoria')
    monto = data.get('monto')
    descripcion = data.get('descripcion')
    tipo_quincena = data.get('tipo_quincena')
    fecha_str = data.get('fecha')
    
    if not all([id_categoria, monto, tipo_quincena]):
        return jsonify({'error': 'Category ID, amount, and quinzena type are required'}), 400
    
    if tipo_quincena not in ['primera', 'segunda']:
        return jsonify({'error': 'Invalid quinzena type'}), 400
    
    fecha = datetime.utcnow()
    if fecha_str:
        try:
            fecha = datetime.fromisoformat(fecha_str.replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    new_income = Ingreso(
        id_usuario=user_id,
        id_categoria=id_categoria,
        monto=monto,
        descripcion=descripcion,
        tipo_quincena=tipo_quincena,
        fecha=fecha
    )
    
    try:
        db.session.add(new_income)
        db.session.commit()
        return jsonify({'message': 'Income created successfully', 'income': new_income.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create income'}), 500

@ingreso_bp.route('/incomes/<int:income_id>', methods=['PUT'])
def update_income(income_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    income = Ingreso.query.filter_by(id=income_id, id_usuario=user_id).first()
    if not income:
        return jsonify({'error': 'Income not found'}), 404
    
    data = request.get_json()
    
    if 'id_categoria' in data:
        income.id_categoria = data['id_categoria']
    if 'monto' in data:
        income.monto = data['monto']
    if 'descripcion' in data:
        income.descripcion = data['descripcion']
    if 'tipo_quincena' in data and data['tipo_quincena'] in ['primera', 'segunda']:
        income.tipo_quincena = data['tipo_quincena']
    if 'fecha' in data:
        try:
            income.fecha = datetime.fromisoformat(data['fecha'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    try:
        db.session.commit()
        return jsonify({'message': 'Income updated successfully', 'income': income.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update income'}), 500

@ingreso_bp.route('/incomes/<int:income_id>', methods=['DELETE'])
def delete_income(income_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    income = Ingreso.query.filter_by(id=income_id, id_usuario=user_id).first()
    if not income:
        return jsonify({'error': 'Income not found'}), 404
    
    try:
        db.session.delete(income)
        db.session.commit()
        return jsonify({'message': 'Income deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete income'}), 500

