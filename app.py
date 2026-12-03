import os
from flask import Flask
from data.database import db
from models.usuario import Usuario
from models.evento import Evento
from controllers.auth_controller import auth_bp
from controllers.evento_controller import evento_bp
from controllers.api_controller import api_bp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chave-secreta-dw2-fatec")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///eventos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(auth_bp)
app.register_blueprint(evento_bp)
app.register_blueprint(api_bp)


def inicializar_banco():
    db.create_all()
    if Usuario.query.count() == 0:
        organizador = Usuario(nome="Coordenação FATEC", email="admin@fatec.sp.gov.br", perfil="organizador")
        organizador.definir_senha("123456")

        participante = Usuario(nome="Aluno DSM", email="aluno@fatec.sp.gov.br", perfil="participante")
        participante.definir_senha("123456")

        db.session.add_all([organizador, participante])
        db.session.commit()

        eventos_iniciais = [
            Evento(
                titulo="Semana de Tecnologia DSM",
                descricao="Palestras sobre Flask, APIs REST e Engenharia de Software.",
                data_evento="2026-12-10",
                horario="19:00",
                local="Auditório Principal",
                vagas=80,
                organizador_id=organizador.id,
            ),
            Evento(
                titulo="Workshop de Git e GitHub",
                descricao="Prática de branches, pull requests e code review.",
                data_evento="2026-12-15",
                horario="20:00",
                local="Laboratório 02",
                vagas=40,
                organizador_id=organizador.id,
            ),
        ]
        db.session.add_all(eventos_iniciais)
        db.session.commit()


with app.app_context():
    inicializar_banco()


if __name__ == "__main__":
    app.run(debug=True)