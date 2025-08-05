from flask import Blueprint, request, jsonify
from src.extensions import db
from src.models import User

# Cria um "Blueprint" para organizar as rotas
user_bp = Blueprint('user_bp', __name__)

@user_bp.route('/users', methods=['POST'])
def add_user():
    data = request.get_json()
    new_user = User(
        username=data['username'], 
        department=data.get('department'), 
        cost_center=data.get('cost_center'), 
        unit=data.get('unit')
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

@user_bp.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{
        'id': user.id, 
        'username': user.username, 
        'department': user.department, 
        'cost_center': user.cost_center, 
        'unit': user.unit
    } for user in users])

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({
        'id': user.id, 
        'username': user.username, 
        'department': user.department, 
        'cost_center': user.cost_center, 
        'unit': user.unit
    })

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    user.username = data.get('username', user.username)
    user.department = data.get('department', user.department)
    user.cost_center = data.get('cost_center', user.cost_center)
    user.unit = data.get('unit', user.unit)
    db.session.commit()
    return jsonify({'message': 'User updated successfully'})

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully'})