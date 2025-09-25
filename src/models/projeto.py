from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Projeto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    tipo_sistema = db.Column(db.String(50), nullable=False)  # web, desktop, api, etc.
    tipo_banco = db.Column(db.String(50), nullable=False)  # sqlite, postgresql, mysql, etc.
    status = db.Column(db.String(20), default='planejamento')  # planejamento, desenvolvimento, concluido
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamento com tabelas do projeto
    tabelas = db.relationship('TabelaProjeto', backref='projeto', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Projeto {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'descricao': self.descricao,
            'tipo_sistema': self.tipo_sistema,
            'tipo_banco': self.tipo_banco,
            'status': self.status,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'tabelas': [tabela.to_dict() for tabela in self.tabelas]
        }

class TabelaProjeto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    projeto_id = db.Column(db.Integer, db.ForeignKey('projeto.id'), nullable=False)
    
    # Relacionamento com campos da tabela
    campos = db.relationship('CampoProjeto', backref='tabela', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<TabelaProjeto {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'descricao': self.descricao,
            'projeto_id': self.projeto_id,
            'campos': [campo.to_dict() for campo in self.campos]
        }

class CampoProjeto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # string, integer, boolean, date, etc.
    tamanho = db.Column(db.Integer, nullable=True)  # para campos string
    obrigatorio = db.Column(db.Boolean, default=False)
    chave_primaria = db.Column(db.Boolean, default=False)
    chave_estrangeira = db.Column(db.String(100), nullable=True)  # referencia para outra tabela
    valor_padrao = db.Column(db.String(100), nullable=True)
    descricao = db.Column(db.Text, nullable=True)
    tabela_id = db.Column(db.Integer, db.ForeignKey('tabela_projeto.id'), nullable=False)
    
    def __repr__(self):
        return f'<CampoProjeto {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'tipo': self.tipo,
            'tamanho': self.tamanho,
            'obrigatorio': self.obrigatorio,
            'chave_primaria': self.chave_primaria,
            'chave_estrangeira': self.chave_estrangeira,
            'valor_padrao': self.valor_padrao,
            'descricao': self.descricao,
            'tabela_id': self.tabela_id
        }

