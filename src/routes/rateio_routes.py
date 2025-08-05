# Routes for User-Cost Item Association and Rateio Logic
from flask import request, jsonify
from . import app, db # Assuming app and db are initialized in __init__.py or main.py
from .models import User, CostItem, UserCostItemAssociation

@app.route("/associate_user_cost_item", methods=["POST"])
def associate_user_cost_item():
    data = request.get_json()
    user_id = data.get("user_id")
    cost_item_id = data.get("cost_item_id")

    user = User.query.get(user_id)
    cost_item = CostItem.query.get(cost_item_id)

    if not user or not cost_item:
        return jsonify({"message": "User or Cost Item not found"}), 404

    # Check if association already exists
    existing_association = UserCostItemAssociation.query.filter_by(user_id=user_id, cost_item_id=cost_item_id).first()
    if existing_association:
        return jsonify({"message": "User already associated with this cost item"}), 409 # Conflict

    association = UserCostItemAssociation(user_id=user_id, cost_item_id=cost_item_id)
    db.session.add(association)
    db.session.commit()
    return jsonify({"message": "User associated with cost item successfully"}), 201

@app.route("/disassociate_user_cost_item", methods=["POST"])
def disassociate_user_cost_item():
    data = request.get_json()
    user_id = data.get("user_id")
    cost_item_id = data.get("cost_item_id")
    association = UserCostItemAssociation.query.filter_by(user_id=user_id, cost_item_id=cost_item_id).first()
    if association:
        db.session.delete(association)
        db.session.commit()
        return jsonify({"message": "User disassociated from cost item successfully"})
    return jsonify({"message": "Association not found"}), 404

@app.route("/rateio/<int:cost_item_id>", methods=["GET"])
def get_rateio_for_cost_item(cost_item_id):
    cost_item = CostItem.query.get_or_404(cost_item_id)
    associations = UserCostItemAssociation.query.filter_by(cost_item_id=cost_item.id).all()
    num_users = len(associations)

    if num_users == 0:
        return jsonify({"message": "No users associated with this cost item. Cannot calculate rateio."}), 400

    cost_per_user = cost_item.total_value / num_users
    
    result = {
        "cost_item_name": cost_item.name,
        "total_value": cost_item.total_value,
        "number_of_users": num_users,
        "cost_per_user": cost_per_user,
        "users_share": []
    }
    for assoc in associations:
        user = User.query.get(assoc.user_id)
        result["users_share"].append({
            "user_id": user.id,
            "username": user.username,
            "department": user.department,
            "cost_center": user.cost_center,
            "unit": user.unit,
            "share_value": cost_per_user
        })
    return jsonify(result)

@app.route("/rateio/all", methods=["GET"])
def get_rateio_all():
    all_cost_items = CostItem.query.all()
    full_rateio_report = []

    for cost_item in all_cost_items:
        associations = UserCostItemAssociation.query.filter_by(cost_item_id=cost_item.id).all()
        num_users = len(associations)

        if num_users == 0:
            item_report = {
                "cost_item_id": cost_item.id,
                "cost_item_name": cost_item.name,
                "total_value": cost_item.total_value,
                "message": "No users associated, rateio not applicable.",
                "cost_per_user": 0,
                "users_share": []
            }
        else:
            cost_per_user = cost_item.total_value / num_users
            item_report = {
                "cost_item_id": cost_item.id,
                "cost_item_name": cost_item.name,
                "total_value": cost_item.total_value,
                "number_of_users": num_users,
                "cost_per_user": cost_per_user,
                "users_share": []
            }
            for assoc in associations:
                user = User.query.get(assoc.user_id)
                item_report["users_share"].append({
                    "user_id": user.id,
                    "username": user.username,
                    "department": user.department,
                    "cost_center": user.cost_center,
                    "unit": user.unit,
                    "share_value": cost_per_user
                })
        full_rateio_report.append(item_report)
    
    return jsonify(full_rateio_report)
