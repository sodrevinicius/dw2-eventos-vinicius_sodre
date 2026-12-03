from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.evento import Evento
from data.evento_dao import EventoDAO
from controllers.auth_controller import organizador_required

evento_bp = Blueprint("evento", __name__)


@evento_bp.route("/")
def index():
    eventos = EventoDAO.listar_todos()
    return render_template("index.html", eventos=eventos)


@evento_bp.route("/eventos/novo", methods=["GET", "POST"])
@organizador_required
def novo():
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        descricao = request.form.get("descricao", "").strip()
        data_evento = request.form.get("data_evento", "").strip()
        horario = request.form.get("horario", "").strip()
        local = request.form.get("local", "").strip()
        vagas_raw = request.form.get("vagas", "30").strip()

        if not titulo or not data_evento or not horario or not local:
            flash("Preencha todos os campos obrigatórios.", "erro")
            return render_template("form_evento.html", evento=None)

        try:
            vagas = int(vagas_raw)
            if vagas <= 0:
                raise ValueError
        except ValueError:
            flash("Informe um número válido de vagas maior que zero.", "erro")
            return render_template("form_evento.html", evento=None)

        evento = Evento(
            titulo=titulo,
            descricao=descricao,
            data_evento=data_evento,
            horario=horario,
            local=local,
            vagas=vagas,
            organizador_id=session.get("usuario_id"),
        )
        EventoDAO.salvar(evento)
        flash("Evento cadastrado com sucesso!", "sucesso")
        return redirect(url_for("evento.index"))

    return render_template("form_evento.html", evento=None)


@evento_bp.route("/eventos/editar/<int:evento_id>", methods=["GET", "POST"])
@organizador_required
def editar(evento_id):
    evento = EventoDAO.buscar_por_id(evento_id)
    if not evento:
        flash("Evento não encontrado.", "erro")
        return redirect(url_for("evento.index"))

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        data_evento = request.form.get("data_evento", "").strip()
        horario = request.form.get("horario", "").strip()
        local = request.form.get("local", "").strip()
        vagas_raw = request.form.get("vagas", "30").strip()

        if not titulo or not data_evento or not horario or not local:
            flash("Preencha todos os campos obrigatórios.", "erro")
            return render_template("form_evento.html", evento=evento)

        try:
            vagas = int(vagas_raw)
            if vagas <= 0:
                raise ValueError
        except ValueError:
            flash("Informe um número válido de vagas.", "erro")
            return render_template("form_evento.html", evento=evento)

        evento.titulo = titulo
        evento.descricao = request.form.get("descricao", "").strip()
        evento.data_evento = data_evento
        evento.horario = horario
        evento.local = local
        evento.vagas = vagas

        EventoDAO.atualizar()
        flash("Evento atualizado com sucesso!", "sucesso")
        return redirect(url_for("evento.index"))

    return render_template("form_evento.html", evento=evento)


@evento_bp.route("/eventos/excluir/<int:evento_id>", methods=["POST"])
@organizador_required
def excluir(evento_id):
    evento = EventoDAO.buscar_por_id(evento_id)
    if not evento:
        flash("Evento não encontrado.", "erro")
        return redirect(url_for("evento.index"))

    EventoDAO.excluir(evento)
    flash("Evento excluído com sucesso!", "sucesso")
    return redirect(url_for("evento.index"))