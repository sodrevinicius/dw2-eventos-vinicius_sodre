from data.database import db


class Evento(db.Model):
    __tablename__ = "eventos"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    data_evento = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    horario = db.Column(db.String(5), nullable=False)       # HH:MM
    local = db.Column(db.String(120), nullable=False)
    vagas = db.Column(db.Integer, nullable=False, default=30)
    organizador_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "descricao": self.descricao or "",
            "data_evento": self.data_evento,
            "horario": self.horario,
            "local": self.local,
            "vagas": self.vagas,
            "organizador_id": self.organizador_id,
        }