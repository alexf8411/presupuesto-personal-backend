from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.gasto import Gasto
from datetime import datetime

gasto_bp = Blueprint('gasto', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@gasto_bp.route('/expenses', methods=['GET'])
def get_expenses():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    expenses = Gasto.query.filter_by(id_usuario=user_id).all()
    return jsonify({'expenses': [expense.to_dict() for expense in expenses]}), 200

@gasto_bp.route('/expenses', methods=['POST'])
def create_expense():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    id_categoria = data.get('id_categoria')
    monto_estimado = data.get('monto_estimado')
    monto_real = data.get('monto_real', 0.0)
    descripcion = data.get('descripcion')
    tipo_gasto = data.get('tipo_gasto')
    cronograma = data.get('cronograma')
    fecha_str = data.get('fecha')
    
    if not all([id_categoria, monto_estimado, tipo_gasto]):
        return jsonify({'error': 'Category ID, estimated amount, and expense type are required'}), 400
    
    if tipo_gasto not in ['fijo', 'variable']:
        return jsonify({'error': 'Invalid expense type'}), 400
    
    fecha = datetime.utcnow()
    if fecha_str:
        try:
            fecha = datetime.fromisoformat(fecha_str.replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    new_expense = Gasto(
        id_usuario=user_id,
        id_categoria=id_categoria,
        monto_estimado=monto_estimado,
        monto_real=monto_real,
        descripcion=descripcion,
        tipo_gasto=tipo_gasto,
        cronograma=cronograma,
        fecha=fecha
    )
    
    try:
        db.session.add(new_expense)
        db.session.commit()
        return jsonify({'message': 'Expense created successfully', 'expense': new_expense.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create expense'}), 500

@gasto_bp.route('/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    expense = Gasto.query.filter_by(id=expense_id, id_usuario=user_id).first()
    if not expense:
        return jsonify({'error': 'Expense not found'}), 404
    
    data = request.get_json()
    
    if 'id_categoria' in data:
        expense.id_categoria = data['id_categoria']
    if 'monto_estimado' in data:
        expense.monto_estimado = data['monto_estimado']
    if 'monto_real' in data:
        expense.monto_real = data['monto_real']
    if 'descripcion' in data:
        expense.descripcion = data['descripcion']
    if 'tipo_gasto' in data and data['tipo_gasto'] in ['fijo', 'variable']:
        expense.tipo_gasto = data['tipo_gasto']
    if 'cronograma' in data:
        expense.cronograma = data['cronograma']
    if 'fecha' in data:
        try:
            expense.fecha = datetime.fromisoformat(data['fecha'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    
    try:
        db.session.commit()
        return jsonify({'message': 'Expense updated successfully', 'expense': expense.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update expense'}), 500

@gasto_bp.route('/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    expense = Gasto.query.filter_by(id=expense_id, id_usuario=user_id).first()
    if not expense:
        return jsonify({'error': 'Expense not found'}), 404
    
    try:
        db.session.delete(expense)
        db.session.commit()
        return jsonify({'message': 'Expense deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete expense'}), 500

