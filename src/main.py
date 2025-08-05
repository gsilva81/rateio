import os
import sys
from decimal import Decimal
from flask import Flask, jsonify, request, render_template, flash, redirect, url_for
from sqlalchemy.exc import IntegrityError

# Define diretório base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

# Importações internas
from extensions import db
from models import User, CostItem, UserCostItemAssociation


def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, '../templates'),
        static_folder=os.path.join(BASE_DIR, '../static')
    )

    # Configurações da aplicação
    app.config.update(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'rateio.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SECRET_KEY="dev-sec-key-2024v2"
    )

    # Inicializa o SQLAlchemy
    db.init_app(app)

    # Finaliza sessões ao fim da requisição
    @app.teardown_appcontext
    def cleanup_session(exception=None):
        db.session.remove()

    # ========== HELPERS ==========

    def user_to_dict(user):
        return {
            "id": user.id,
            "username": user.username,
            "department": user.department or "",
            "cost_center": user.cost_center or "",
            "unit": user.unit or ""
        }

    def item_to_dict(item):
        return {
            "id": item.id,
            "name": item.name,
            "total_value": float(item.total_value) if item.total_value else 0.0
        }

    # ========== ROTAS FRONTEND ==========

    @app.route("/")
    def index():
        stats = {
            'users': User.query.count(),
            'items': CostItem.query.count(),
            'associations': UserCostItemAssociation.query.count()
        }
        return render_template("index.html", stats=stats)

    @app.route("/manage_users", methods=["GET", "POST"])
    def manage_users():
        if request.method == "POST":
            try:
                user = User(
                    username=request.form.get("username"),
                    department=request.form.get("department"),
                    cost_center=request.form.get("cost_center"),
                    unit=request.form.get("unit")
                )
                db.session.add(user)
                db.session.commit()
                flash("Usuário cadastrado com sucesso!", "success")
            except IntegrityError:
                db.session.rollback()
                flash("Erro: Nome de usuário já existe!", "danger")
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao cadastrar: {str(e)}", "danger")

        users = User.query.order_by(User.username).all()
        return render_template("manage_users.html", users=users)

    @app.route("/delete_user/<int:id>", methods=["POST"])
    def delete_user(id):
        try:
            user = db.session.get(User, id)
            if not user:
                flash("Usuário não encontrado", "danger")
                return redirect(url_for("manage_users"))

            db.session.delete(user)
            db.session.commit()
            flash("Usuário excluído com sucesso!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao excluir: {str(e)}", "danger")
        return redirect(url_for("manage_users"))

    @app.route("/edit_user/<int:id>", methods=["GET", "POST"])
    def edit_user(id):
        user = db.session.get(User, id)
        if not user:
            flash("Usuário não encontrado", "danger")
            return redirect(url_for("manage_users"))

        if request.method == "POST":
            try:
                user.username = request.form.get("username")
                user.department = request.form.get("department")
                user.cost_center = request.form.get("cost_center")
                user.unit = request.form.get("unit")
                db.session.commit()
                flash("Alterações salvas com sucesso!", "success")
                return redirect(url_for("manage_users"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro na atualização: {str(e)}", "danger")
        return render_template("edit_user.html", user=user)

    @app.route("/manage_cost_items", methods=["GET", "POST"])
    def manage_cost_items():
        if request.method == "POST":
            try:
                name = request.form.get("name")
                total_value = request.form.get("total_value")

                if not name or not total_value:
                    flash("Nome e valor são obrigatórios!", "danger")
                    return redirect(url_for("manage_cost_items"))

                item = CostItem(
                    name=name,
                    total_value=Decimal(total_value)
                )
                db.session.add(item)
                db.session.commit()
                flash("Item salvo com sucesso!", "success")
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao salvar: {str(e)}", "danger")

        items = CostItem.query.order_by(CostItem.name).all()
        return render_template("manage_cost_items.html", items=items)

    @app.route("/manage_associations", methods=["GET", "POST"])
    def manage_associations():
        if request.method == "POST":
            try:
                user_id = request.form.get("user_id")
                item_id = request.form.get("item_id")

                association = UserCostItemAssociation(
                    user_id=user_id,
                    cost_item_id=item_id
                )
                db.session.add(association)
                db.session.commit()
                flash("Associação criada com sucesso!", "success")
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao associar: {str(e)}", "danger")

        users = User.query.all()
        items = CostItem.query.all()
        associations = UserCostItemAssociation.query.all()
        return render_template("manage_associations.html",
                               users=users,
                               items=items,
                               associations=associations)

    @app.route("/view_rateio")
    def view_rateio():
        rateio_data = calcular_rateio() # type: ignore
        return render_template("view_rateio.html", rateio_data=rateio_data)
# Adicione estas rotas no seu main.py

    @app.route("/delete_item/<int:id>", methods=["POST"]) # type: ignore
    def delete_item(id):
        try:
            item = db.session.get(CostItem, id)
            if not item:
                flash("Item não encontrado", "danger")
                return redirect(url_for("manage_cost_items"))

            db.session.delete(item)
            db.session.commit()
            flash("Item excluído com sucesso!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao excluir: {str(e)}", "danger")
        return redirect(url_for("manage_cost_items"))

    @app.route("/edit_item/<int:id>", methods=["GET", "POST"]) # type: ignore
    def edit_item(id):
        item = db.session.get(CostItem, id)
        if not item:
            flash("Item não encontrado", "danger")
            return redirect(url_for("manage_cost_items"))

        if request.method == "POST":
            try:
                name = request.form.get("name")
                total_value = request.form.get("total_value")

                if not name or not total_value:
                    flash("Nome e valor são obrigatórios!", "danger")
                    return redirect(url_for("edit_item", id=id))

                item.name = name
                item.total_value = Decimal(total_value)
                db.session.commit()
                flash("Item atualizado com sucesso!", "success")
                return redirect(url_for("manage_cost_items"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro na atualização: {str(e)}", "danger")

        return render_template("edit_item.html", item=item)
    # ========== ROTAS API ==========

    @app.route("/api/users", methods=["GET"])
    def api_get_users():
        try:
            users = User.query.order_by(User.username).all()
            return jsonify([user_to_dict(u) for u in users])
        except Exception as e:
            app.logger.error(f"ERRO GET /users: {str(e)}")
            return jsonify({"error": "Erro ao buscar usuários"}), 500

    @app.route("/api/users", methods=["POST"])
    def api_create_user():
        try:
            data = request.get_json()
            if not data.get("username"):
                return jsonify({"error": "Username é obrigatório"}), 400

            user = User(
                username=data["username"],
                department=data.get("department", ""),
                cost_center=data.get("cost_center", ""),
                unit=data.get("unit", "")
            )
            db.session.add(user)
            db.session.commit()
            return jsonify(user_to_dict(user)), 201
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"ERRO POST /users: {str(e)}")
            return jsonify({"error": "Erro ao criar usuário"}), 500

    @app.route("/api/cost-items", methods=["GET"])
    def get_cost_items():
        try:
            items = CostItem.query.order_by(CostItem.name).all()
            return jsonify([item_to_dict(i) for i in items])
        except Exception as e:
            app.logger.error(f"ERRO GET /cost-items: {str(e)}")
            return jsonify({"error": "Erro ao buscar itens"}), 500

    @app.route("/api/cost-items", methods=["POST"])
    def create_cost_item():
        try:
            data = request.get_json()
            if not data.get("name") or not data.get("total_value"):
                return jsonify({"error": "Nome e valor são obrigatórios"}), 400

            item = CostItem(
                name=data["name"],
                total_value=Decimal(str(data["total_value"]))
            )
            db.session.add(item)
            db.session.commit()
            return jsonify(item_to_dict(item)), 201
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"ERRO POST /cost-items: {str(e)}")
            return jsonify({"error": "Erro ao criar item"}), 500

    @app.route("/api/associations", methods=["GET"])
    def get_associations():
        try:
            associations = UserCostItemAssociation.query.all()
            result = []
            for a in associations:
                user = db.session.get(User, a.user_id)
                item = db.session.get(CostItem, a.cost_item_id)
                if user and item:
                    result.append({
                        "user_id": a.user_id,
                        "username": user.username,
                        "cost_item_id": a.cost_item_id,
                        "item_name": item.name
                    })
            return jsonify(result)
        except Exception as e:
            app.logger.error(f"ERRO GET /associations: {str(e)}")
            return jsonify({"error": "Erro ao buscar associações"}), 500

    @app.route("/api/associations", methods=["POST"])
    def create_association():
        try:
            data = request.get_json()
            if not data.get("user_id") or not data.get("cost_item_id"):
                return jsonify({"error": "IDs são obrigatórios"}), 400

            user = db.session.get(User, data["user_id"])
            item = db.session.get(CostItem, data["cost_item_id"])
            if not user or not item:
                return jsonify({"error": "Usuário ou item inválido"}), 400

            association = UserCostItemAssociation(
                user_id=data["user_id"],
                cost_item_id=data["cost_item_id"]
            )
            db.session.add(association)
            db.session.commit()
            return jsonify({"message": "Associação criada"}), 201
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"ERRO POST /associations: {str(e)}")
            return jsonify({"error": "Erro ao associar"}), 500

    # ========== LÓGICA DE RATEIO ==========

    def calcular_rateio():
        """
        Função que calcula o rateio dos custos entre os usuários
        Retorna uma lista de dicionários agrupados por item
        """
        items = CostItem.query.all()
        rateio_final = []

        for item in items:
            associations = UserCostItemAssociation.query.filter_by(cost_item_id=item.id).all()
            qtd_usuarios = len(associations)

            if qtd_usuarios == 0:
                continue

            # Calcula valores
            total_item = float(item.total_value)
            custo_por_usuario = total_item / qtd_usuarios if qtd_usuarios > 0 else 0
            porcentagem_por_usuario = (custo_por_usuario / total_item * 100) if total_item > 0 else 0

            # Coleta dados dos usuários
            usuarios_item = []
            for assoc in associations:
                user = db.session.get(User, assoc.user_id)
                if user:
                    usuarios_item.append({
                        "username": user.username,
                        "department": user.department,
                        "cost_center": user.cost_center,
                        "unit": user.unit,
                        "valor_rateado": custo_por_usuario,
                        "porcentagem": porcentagem_por_usuario
                    })

            rateio_final.append({
                "item_name": item.name,
                "total_value": total_item,
                "qtd_usuarios": qtd_usuarios,
                "custo_por_usuario": custo_por_usuario,
                "usuarios": usuarios_item
            })

        return rateio_final

    # Inicializa a base de dados dentro do contexto da aplicação
    with app.app_context():
        os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)