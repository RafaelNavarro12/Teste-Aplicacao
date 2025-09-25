from flask import Blueprint, jsonify, request
from src.models.projeto import Projeto, TabelaProjeto, CampoProjeto, db

projeto_bp = Blueprint('projeto', __name__)

@projeto_bp.route('/projetos', methods=['GET'])
def get_projetos():
    """Lista todos os projetos"""
    projetos = Projeto.query.all()
    return jsonify([projeto.to_dict() for projeto in projetos])

@projeto_bp.route('/projetos', methods=['POST'])
def create_projeto():
    """Cria um novo projeto"""
    data = request.json
    
    projeto = Projeto(
        nome=data['nome'],
        descricao=data.get('descricao', ''),
        tipo_sistema=data['tipo_sistema'],
        tipo_banco=data['tipo_banco']
    )
    
    db.session.add(projeto)
    db.session.commit()
    
    return jsonify(projeto.to_dict()), 201

@projeto_bp.route('/projetos/<int:projeto_id>', methods=['GET'])
def get_projeto(projeto_id):
    """Obtém um projeto específico"""
    projeto = Projeto.query.get_or_404(projeto_id)
    return jsonify(projeto.to_dict())

@projeto_bp.route('/projetos/<int:projeto_id>', methods=['PUT'])
def update_projeto(projeto_id):
    """Atualiza um projeto"""
    projeto = Projeto.query.get_or_404(projeto_id)
    data = request.json
    
    projeto.nome = data.get('nome', projeto.nome)
    projeto.descricao = data.get('descricao', projeto.descricao)
    projeto.tipo_sistema = data.get('tipo_sistema', projeto.tipo_sistema)
    projeto.tipo_banco = data.get('tipo_banco', projeto.tipo_banco)
    projeto.status = data.get('status', projeto.status)
    
    db.session.commit()
    return jsonify(projeto.to_dict())

@projeto_bp.route('/projetos/<int:projeto_id>', methods=['DELETE'])
def delete_projeto(projeto_id):
    """Remove um projeto"""
    projeto = Projeto.query.get_or_404(projeto_id)
    db.session.delete(projeto)
    db.session.commit()
    return '', 204

@projeto_bp.route('/projetos/<int:projeto_id>/tabelas', methods=['POST'])
def create_tabela(projeto_id):
    """Adiciona uma tabela ao projeto"""
    projeto = Projeto.query.get_or_404(projeto_id)
    data = request.json
    
    tabela = TabelaProjeto(
        nome=data['nome'],
        descricao=data.get('descricao', ''),
        projeto_id=projeto_id
    )
    
    db.session.add(tabela)
    db.session.commit()
    
    return jsonify(tabela.to_dict()), 201

@projeto_bp.route('/tabelas/<int:tabela_id>/campos', methods=['POST'])
def create_campo(tabela_id):
    """Adiciona um campo à tabela"""
    tabela = TabelaProjeto.query.get_or_404(tabela_id)
    data = request.json
    
    campo = CampoProjeto(
        nome=data['nome'],
        tipo=data['tipo'],
        tamanho=data.get('tamanho'),
        obrigatorio=data.get('obrigatorio', False),
        chave_primaria=data.get('chave_primaria', False),
        chave_estrangeira=data.get('chave_estrangeira'),
        valor_padrao=data.get('valor_padrao'),
        descricao=data.get('descricao', ''),
        tabela_id=tabela_id
    )
    
    db.session.add(campo)
    db.session.commit()
    
    return jsonify(campo.to_dict()), 201

@projeto_bp.route('/projetos/<int:projeto_id>/gerar-codigo', methods=['POST'])
def gerar_codigo_projeto(projeto_id):
    """Gera o código do sistema baseado no projeto"""
    projeto = Projeto.query.get_or_404(projeto_id)
    
    # Aqui será implementada a lógica de geração de código
    # Por enquanto, retorna uma estrutura básica
    codigo_gerado = {
        'models': {},
        'routes': {},
        'database_schema': {},
        'requirements': []
    }
    
    # Gerar modelos SQLAlchemy para cada tabela
    for tabela in projeto.tabelas:
        model_code = gerar_modelo_sqlalchemy(tabela)
        codigo_gerado['models'][tabela.nome] = model_code
        
        # Gerar rotas CRUD básicas
        routes_code = gerar_rotas_crud(tabela)
        codigo_gerado['routes'][tabela.nome] = routes_code
    
    # Gerar schema do banco de dados
    codigo_gerado['database_schema'] = gerar_schema_banco(projeto)
    
    # Definir dependências
    codigo_gerado['requirements'] = [
        'Flask==2.3.3',
        'Flask-SQLAlchemy==3.0.5',
        'Flask-CORS==4.0.0'
    ]
    
    return jsonify(codigo_gerado)

def gerar_modelo_sqlalchemy(tabela):
    """Gera código do modelo SQLAlchemy para uma tabela"""
    imports = "from flask_sqlalchemy import SQLAlchemy\nfrom datetime import datetime\n\ndb = SQLAlchemy()\n\n"
    
    class_def = f"class {tabela.nome.capitalize()}(db.Model):\n"
    class_def += f"    __tablename__ = '{tabela.nome.lower()}'\n\n"
    
    for campo in tabela.campos:
        tipo_sql = mapear_tipo_sqlalchemy(campo.tipo, campo.tamanho)
        constraints = []
        
        if campo.chave_primaria:
            constraints.append("primary_key=True")
        if campo.obrigatorio:
            constraints.append("nullable=False")
        if campo.valor_padrao:
            constraints.append(f"default='{campo.valor_padrao}'")
            
        constraints_str = ", ".join(constraints)
        if constraints_str:
            constraints_str = ", " + constraints_str
            
        class_def += f"    {campo.nome} = db.Column({tipo_sql}{constraints_str})\n"
    
    # Adicionar métodos padrão
    class_def += f"\n    def __repr__(self):\n"
    class_def += f"        return f'<{tabela.nome.capitalize()} {{self.id}}>'\n\n"
    
    class_def += f"    def to_dict(self):\n"
    class_def += f"        return {{\n"
    for campo in tabela.campos:
        class_def += f"            '{campo.nome}': self.{campo.nome},\n"
    class_def += f"        }}\n"
    
    return imports + class_def

def gerar_rotas_crud(tabela):
    """Gera rotas CRUD básicas para uma tabela"""
    nome_classe = tabela.nome.capitalize()
    nome_rota = tabela.nome.lower()
    
    code = f"from flask import Blueprint, jsonify, request\n"
    code += f"from src.models.{nome_rota} import {nome_classe}, db\n\n"
    code += f"{nome_rota}_bp = Blueprint('{nome_rota}', __name__)\n\n"
    
    # GET all
    code += f"@{nome_rota}_bp.route('/{nome_rota}s', methods=['GET'])\n"
    code += f"def get_{nome_rota}s():\n"
    code += f"    items = {nome_classe}.query.all()\n"
    code += f"    return jsonify([item.to_dict() for item in items])\n\n"
    
    # POST
    code += f"@{nome_rota}_bp.route('/{nome_rota}s', methods=['POST'])\n"
    code += f"def create_{nome_rota}():\n"
    code += f"    data = request.json\n"
    code += f"    item = {nome_classe}(**data)\n"
    code += f"    db.session.add(item)\n"
    code += f"    db.session.commit()\n"
    code += f"    return jsonify(item.to_dict()), 201\n\n"
    
    # GET by ID
    code += f"@{nome_rota}_bp.route('/{nome_rota}s/<int:item_id>', methods=['GET'])\n"
    code += f"def get_{nome_rota}(item_id):\n"
    code += f"    item = {nome_classe}.query.get_or_404(item_id)\n"
    code += f"    return jsonify(item.to_dict())\n\n"
    
    # PUT
    code += f"@{nome_rota}_bp.route('/{nome_rota}s/<int:item_id>', methods=['PUT'])\n"
    code += f"def update_{nome_rota}(item_id):\n"
    code += f"    item = {nome_classe}.query.get_or_404(item_id)\n"
    code += f"    data = request.json\n"
    code += f"    for key, value in data.items():\n"
    code += f"        setattr(item, key, value)\n"
    code += f"    db.session.commit()\n"
    code += f"    return jsonify(item.to_dict())\n\n"
    
    # DELETE
    code += f"@{nome_rota}_bp.route('/{nome_rota}s/<int:item_id>', methods=['DELETE'])\n"
    code += f"def delete_{nome_rota}(item_id):\n"
    code += f"    item = {nome_classe}.query.get_or_404(item_id)\n"
    code += f"    db.session.delete(item)\n"
    code += f"    db.session.commit()\n"
    code += f"    return '', 204\n"
    
    return code

def gerar_schema_banco(projeto):
    """Gera o schema SQL para o banco de dados"""
    schema = {
        'tipo_banco': projeto.tipo_banco,
        'tabelas': []
    }
    
    for tabela in projeto.tabelas:
        tabela_schema = {
            'nome': tabela.nome,
            'campos': []
        }
        
        for campo in tabela.campos:
            campo_schema = {
                'nome': campo.nome,
                'tipo': mapear_tipo_sql(campo.tipo, campo.tamanho, projeto.tipo_banco),
                'obrigatorio': campo.obrigatorio,
                'chave_primaria': campo.chave_primaria,
                'chave_estrangeira': campo.chave_estrangeira,
                'valor_padrao': campo.valor_padrao
            }
            tabela_schema['campos'].append(campo_schema)
        
        schema['tabelas'].append(tabela_schema)
    
    return schema

def mapear_tipo_sqlalchemy(tipo, tamanho=None):
    """Mapeia tipos de campo para tipos SQLAlchemy"""
    mapeamento = {
        'string': f'db.String({tamanho or 255})',
        'text': 'db.Text',
        'integer': 'db.Integer',
        'float': 'db.Float',
        'boolean': 'db.Boolean',
        'date': 'db.Date',
        'datetime': 'db.DateTime',
        'time': 'db.Time'
    }
    return mapeamento.get(tipo, 'db.String(255)')

def mapear_tipo_sql(tipo, tamanho=None, tipo_banco='sqlite'):
    """Mapeia tipos de campo para tipos SQL específicos do banco"""
    if tipo_banco == 'postgresql':
        mapeamento = {
            'string': f'VARCHAR({tamanho or 255})',
            'text': 'TEXT',
            'integer': 'INTEGER',
            'float': 'REAL',
            'boolean': 'BOOLEAN',
            'date': 'DATE',
            'datetime': 'TIMESTAMP',
            'time': 'TIME'
        }
    elif tipo_banco == 'mysql':
        mapeamento = {
            'string': f'VARCHAR({tamanho or 255})',
            'text': 'TEXT',
            'integer': 'INT',
            'float': 'FLOAT',
            'boolean': 'BOOLEAN',
            'date': 'DATE',
            'datetime': 'DATETIME',
            'time': 'TIME'
        }
    else:  # sqlite
        mapeamento = {
            'string': 'TEXT',
            'text': 'TEXT',
            'integer': 'INTEGER',
            'float': 'REAL',
            'boolean': 'INTEGER',
            'date': 'TEXT',
            'datetime': 'TEXT',
            'time': 'TEXT'
        }
    
    return mapeamento.get(tipo, 'TEXT')

