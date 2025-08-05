from extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    department = db.Column(db.String(100))
    cost_center = db.Column(db.String(50))
    unit = db.Column(db.String(50))
    cost_item_associations = db.relationship('UserCostItemAssociation', backref='user', cascade='all, delete-orphan')

class CostItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)  # Campo obrigatório
    total_value = db.Column(db.Numeric(10, 2), nullable=False)  # 10 dígitos, 2 decimais

class UserCostItemAssociation(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    cost_item_id = db.Column(db.Integer, db.ForeignKey('cost_item.id'), primary_key=True)
    