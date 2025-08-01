from flask import Blueprint, request, jsonify, session
from src.models.user import db
from src.models.categoria import Categoria

categoria_bp = Blueprint('categoria', __name__)

def require_auth():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return user_id

@categoria_bp.route('/categories', methods=['GET'])
def get_categories():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    categories = Categoria.query.filter_by(id_usuario=user_id).all()
    return jsonify({'categories': [cat.to_dict() for cat in categories]}), 200

@categoria_bp.route('/categories', methods=['POST'])
def create_category():
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    nombre = data.get('nombre')
    tipo = data.get('tipo')
    
    if not nombre or not tipo:
        return jsonify({'error': 'Name and type are required'}), 400
    
    if tipo not in ['gasto_fijo', 'gasto_variable', 'ingreso']:
        return jsonify({'error': 'Invalid type'}), 400
    
    # Check if category already exists for this user
    existing_category = Categoria.query.filter_by(nombre=nombre, id_usuario=user_id, tipo=tipo).first()
    if existing_category:
        return jsonify({'error': 'Category already exists'}), 400
    
    new_category = Categoria(nombre=nombre, tipo=tipo, id_usuario=user_id)
    
    try:
        db.session.add(new_category)
        db.session.commit()
        return jsonify({'message': 'Category created successfully', 'category': new_category.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create category'}), 500

@categoria_bp.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    category = Categoria.query.filter_by(id=category_id, id_usuario=user_id).first()
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    data = request.get_json()
    nombre = data.get('nombre')
    tipo = data.get('tipo')
    
    if nombre:
        category.nombre = nombre
    if tipo and tipo in ['gasto_fijo', 'gasto_variable', 'ingreso']:
        category.tipo = tipo
    
    try:
        db.session.commit()
        return jsonify({'message': 'Category updated successfully', 'category': category.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update category'}), 500

@categoria_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    user_id = require_auth()
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    category = Categoria.query.filter_by(id=category_id, id_usuario=user_id).first()
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    try:
        db.session.delete(category)
        db.session.commit()
        return jsonify({'message': 'Category deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete category'}), 500

