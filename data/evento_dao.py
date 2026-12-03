from data.database import db
from models.evento import Evento


class EventoDAO:
    @staticmethod
    def listar_todos(termo_busca=None):
        query = Evento.query
        if termo_busca:
            query = query.filter(Evento.titulo.ilike(f"%{termo_busca}%"))
        return query.order_by(Evento.data_evento.asc(), Evento.horario.asc()).all()

    @staticmethod
    def buscar_por_id(evento_id):
        return db.session.get(Evento, evento_id)

    @staticmethod
    def salvar(evento):
        db.session.add(evento)
        db.session.commit()
        return evento

    @staticmethod
    def atualizar():
        db.session.commit()

    @staticmethod
    def excluir(evento):
        db.session.delete(evento)
        db.session.commit()