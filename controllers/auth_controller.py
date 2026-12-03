from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from data.usuario_dao import UsuarioDAO

auth_bp = Blueprint("auth", __name__)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Faça login para acessar esta funcionalidade.", "erro")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


def organizador_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Faça login para continuar.", "erro")
            return redirect(url_for("auth.login"))
        if session.get("usuario_perfil") != "organizador":
            flash("Acesso restrito ao perfil organizador.", "erro")
            return redirect(url_for("evento.index"))
        return f(*args, **kwargs)
    return decorated


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")
        usuario = UsuarioDAO.buscar_por_email(email)

        if usuario and usuario.verificar_senha(senha):
            session["usuario_id"] = usuario.id
            session["usuario_nome"] = usuario.nome
            session["usuario_perfil"] = usuario.perfil
            flash(f"Login realizado com sucesso. Olá, {usuario.nome}!", "sucesso")
            return redirect(url_for("evento.index"))

        flash("E-mail ou senha inválidos.", "erro")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.", "sucesso")
    return redirect(url_for("auth.login"))