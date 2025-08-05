# Routes for Cost Item Management
from flask import request, jsonify
from . import app, db # Assuming app and db are initialized in __init__.py or main.py
from .models import CostItem # Assuming models.py is in the same directory

@app.route("/cost_items", methods=["POST"])
def add_cost_item():
    data = request.get_json()
    new_cost_item = CostItem(name=data["name"], total_value=data["total_value"])
    db.session.add(new_cost_item)
    db.session.commit()
    return jsonify({"message": "Cost item created successfully"}), 201

@app.route("/cost_items", methods=["GET"])
def get_cost_items():
    cost_items = CostItem.query.all()
    return jsonify([{"id": item.id, "name": item.name, "total_value": item.total_value} for item in cost_items])

@app.route("/cost_items/<int:item_id>", methods=["GET"])
def get_cost_item(item_id):
    item = CostItem.query.get_or_404(item_id)
    return jsonify({"id": item.id, "name": item.name, "total_value": item.total_value})

@app.route("/cost_items/<int:item_id>", methods=["PUT"])
def update_cost_item(item_id):
    item = CostItem.query.get_or_404(item_id)
    data = request.get_json()
    item.name = data.get("name", item.name)
    item.total_value = data.get("total_value", item.total_value)
    db.session.commit()
    return jsonify({"message": "Cost item updated successfully"})

@app.route("/cost_items/<int:item_id>", methods=["DELETE"])
def delete_cost_item(item_id):
    item = CostItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Cost item deleted successfully"})
