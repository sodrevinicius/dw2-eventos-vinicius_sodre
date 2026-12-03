import requests
from flask import Blueprint, jsonify, request
from models.evento import Evento
from data.evento_dao import EventoDAO

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/eventos", methods=["GET"])
def listar_eventos():
    termo = request.args.get("q", "").strip() or None
    eventos = EventoDAO.listar_todos(termo_busca=termo)
    return jsonify([e.to_dict() for e in eventos]), 200


@api_bp.route("/eventos/<int:evento_id>", methods=["GET"])
def obter_evento(evento_id):
    evento = EventoDAO.buscar_por_id(evento_id)
    if not evento:
        return jsonify({"erro": "Evento não encontrado."}), 404
    return jsonify(evento.to_dict()), 200


@api_bp.route("/eventos", methods=["POST"])
def criar_evento():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo JSON inválido ou ausente."}), 400

    obrigatorios = ["titulo", "data_evento", "horario", "local"]
    faltando = [campo for campo in obrigatorios if not dados.get(campo)]
    if faltando:
        return jsonify({"erro": f"Campos obrigatórios ausentes: {', '.join(faltando)}"}), 400

    try:
        vagas = int(dados.get("vagas", 30))
        if vagas <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"erro": "O campo 'vagas' deve ser um inteiro positivo."}), 400

    evento = Evento(
        titulo=str(dados["titulo"]).strip(),
        descricao=str(dados.get("descricao", "")).strip(),
        data_evento=str(dados["data_evento"]).strip(),
        horario=str(dados["horario"]).strip(),
        local=str(dados["local"]).strip(),
        vagas=vagas,
    )
    EventoDAO.salvar(evento)
    return jsonify(evento.to_dict()), 201


@api_bp.route("/eventos/<int:evento_id>", methods=["PUT"])
def atualizar_evento(evento_id):
    evento = EventoDAO.buscar_por_id(evento_id)
    if not evento:
        return jsonify({"erro": "Evento não encontrado."}), 404

    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo JSON inválido ou ausente."}), 400

    if "vagas" in dados:
        try:
            vagas = int(dados["vagas"])
            if vagas <= 0:
                raise ValueError
            evento.vagas = vagas
        except (ValueError, TypeError):
            return jsonify({"erro": "O campo 'vagas' deve ser um inteiro positivo."}), 400

    evento.titulo = str(dados.get("titulo", evento.titulo)).strip()
    evento.descricao = str(dados.get("descricao", evento.descricao or "")).strip()
    evento.data_evento = str(dados.get("data_evento", evento.data_evento)).strip()
    evento.horario = str(dados.get("horario", evento.horario)).strip()
    evento.local = str(dados.get("local", evento.local)).strip()

    EventoDAO.atualizar()
    return jsonify(evento.to_dict()), 200


@api_bp.route("/eventos/<int:evento_id>", methods=["DELETE"])
def remover_evento(evento_id):
    evento = EventoDAO.buscar_por_id(evento_id)
    if not evento:
        return jsonify({"erro": "Evento não encontrado."}), 404

    EventoDAO.excluir(evento)
    return jsonify({"mensagem": "Evento removido com sucesso."}), 200


@api_bp.route("/feriados/<int:ano>", methods=["GET"])
def consultar_feriados(ano):
    url = f"https://brasilapi.com.br/api/feriados/v1/{ano}"
    try:
        resposta = requests.get(url, timeout=5)
        if resposta.status_code != 200:
            return jsonify({"erro": "Não foi possível consultar os feriados para este ano."}), 400
        return jsonify(resposta.json()), 200
    except requests.RequestException:
        return jsonify({"erro": "Falha de comunicação com a BrasilAPI externa."}), 502