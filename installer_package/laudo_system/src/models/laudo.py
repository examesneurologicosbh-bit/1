from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Laudo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    codigo_validador = db.Column(db.String(20), unique=True, nullable=False)
    nome_paciente = db.Column(db.String(100), nullable=False)
    numero_controle = db.Column(db.String(20), nullable=False)
    data_nascimento = db.Column(db.Date, nullable=False)
    indicacao = db.Column(db.String(200), nullable=False)
    sexo = db.Column(db.String(10), nullable=False)
    data_exame = db.Column(db.Date, nullable=False)
    rg = db.Column(db.String(20))
    cpf = db.Column(db.String(14))
    convenio = db.Column(db.String(100))
    tipo_exame = db.Column(db.String(100), nullable=False)
    medico_nome = db.Column(db.String(100), nullable=False)
    medico_crm = db.Column(db.String(20), nullable=False)
    medico_rqe = db.Column(db.String(20))
    medico_especialidade = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo_validador': self.codigo_validador,
            'nome_paciente': self.nome_paciente,
            'numero_controle': self.numero_controle,
            'data_nascimento': self.data_nascimento.strftime('%d/%m/%Y') if self.data_nascimento else None,
            'indicacao': self.indicacao,
            'sexo': self.sexo,
            'data_exame': self.data_exame.strftime('%d/%m/%Y') if self.data_exame else None,
            'rg': self.rg,
            'cpf': self.cpf,
            'convenio': self.convenio,
            'tipo_exame': self.tipo_exame,
            'medico_nome': self.medico_nome,
            'medico_crm': self.medico_crm,
            'medico_rqe': self.medico_rqe,
            'medico_especialidade': self.medico_especialidade,
            'created_at': self.created_at.strftime('%d/%m/%Y %H:%M:%S') if self.created_at else None
        }

