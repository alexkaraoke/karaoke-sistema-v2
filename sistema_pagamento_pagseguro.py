"""
SERVIDOR GUEDES-OKÊ AUTO+ v1.0.0
Sistema Completo com Mercado Pago
Desenvolvido para: Alex (Guedes-Okê)
Deploy: Render.com
"""

import os
import json
import sqlite3
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template_string
import mercadopago

# ==========================================
# CONFIGURAÇÕES MERCADO PAGO
# ==========================================

# Pegar das variáveis de ambiente (configurar no Render)
MERCADOPAGO_ACCESS_TOKEN = os.environ.get('MERCADO_PAGO_ACCESS_TOKEN', '')
MERCADOPAGO_PUBLIC_KEY = os.environ.get('MERCADO_PAGO_PUBLIC_KEY', '')

# Inicializar SDK Mercado Pago
sdk = None
if MERCADOPAGO_ACCESS_TOKEN:
    sdk = mercadopago.SDK(MERCADOPAGO_ACCESS_TOKEN)

# ==========================================
# CONFIGURAÇÕES DO SERVIDOR
# ==========================================

PORT = int(os.environ.get('PORT', 8000))
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# ==========================================
# FLASK APP
# ==========================================

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'guedes-oke-secret-2025')

# ==========================================
# DATABASE
# ==========================================

def get_db():
    """Conexão com banco SQLite"""
    db = sqlite3.connect('karaoke.db', check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Inicializa banco de dados completo"""
    db = get_db()
    cursor = db.cursor()
    
    # Tabela de clientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            whatsapp TEXT NOT NULL,
            email TEXT,
            data_nascimento DATE,
            plano TEXT DEFAULT 'avulso',
            creditos INTEGER DEFAULT 0,
            creditos_validade DATE,
            plano_anual_ano INTEGER,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de máquinas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maquinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT UNIQUE NOT NULL,
            cliente_id INTEGER,
            apelido TEXT,
            tipo_sistema TEXT DEFAULT 'windows',
            extensao TEXT DEFAULT '.agb',
            ultimo_nacional TEXT,
            ultimo_internacional TEXT,
            ultimo_gospel TEXT,
            deep_freeze BOOLEAN DEFAULT 0,
            status TEXT DEFAULT 'ativo',
            ultimo_acesso TIMESTAMP,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    ''')
    
    # Tabela de pacotes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pacotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            numero_inicial INTEGER,
            numero_final INTEGER,
            quantidade_musicas INTEGER DEFAULT 10,
            preco_normal DECIMAL(10,2) DEFAULT 25.00,
            preco_pre_venda DECIMAL(10,2) DEFAULT 15.00,
            status TEXT DEFAULT 'disponivel',
            data_lancamento DATE,
            data_pre_venda_inicio DATE,
            data_pre_venda_fim DATE,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de transações (Mercado Pago)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            cliente_id INTEGER,
            preference_id TEXT UNIQUE,
            payment_id TEXT,
            pacotes_json TEXT,
            tipo_arquivo TEXT DEFAULT '.agb',
            valor_total DECIMAL(10,2) NOT NULL,
            status TEXT DEFAULT 'pendente',
            tipo_pagamento TEXT,
            external_reference TEXT,
            pago_em TIMESTAMP,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    ''')
    
    # Tabela de liberações
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS liberacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            transacao_id INTEGER,
            pacotes_liberados TEXT,
            tipo_arquivo TEXT DEFAULT '.agb',
            data_liberacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            baixado BOOLEAN DEFAULT 0,
            data_download TIMESTAMP,
            FOREIGN KEY (transacao_id) REFERENCES transacoes(id)
        )
    ''')
    
    # Tabela de logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT,
            usuario TEXT,
            acao TEXT,
            detalhes TEXT,
            machine_id TEXT,
            ip_address TEXT,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de configurações
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuracoes (
            chave TEXT PRIMARY KEY,
            valor TEXT,
            descricao TEXT,
            atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Inserir configurações padrão
    configs_default = [
        ('teto_maximo', '500', 'Valor máximo por atualização (exceto Gospel)'),
        ('preco_gospel', '200', 'Preço do pacote Gospel'),
        ('preco_nacional', '25', 'Preço padrão nacional'),
        ('preco_internacional', '25', 'Preço padrão internacional'),
        ('preco_pre_venda', '15', 'Preço em pré-venda'),
    ]
    
    for chave, valor, desc in configs_default:
        cursor.execute('''
            INSERT OR IGNORE INTO configuracoes (chave, valor, descricao)
            VALUES (?, ?, ?)
        ''', (chave, valor, desc))
    
    db.commit()
    logger.info("✅ Banco de dados inicializado")

# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def registrar_log(tipo, usuario, acao, detalhes='', machine_id='', ip_address=''):
    """Registra log no banco"""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO logs (tipo, usuario, acao, detalhes, machine_id, ip_address)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (tipo, usuario, acao, detalhes, machine_id, ip_address))
        db.commit()
    except Exception as e:
        logger.error(f"Erro ao registrar log: {e}")

def get_config(chave, default=''):
    """Busca configuração do banco"""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT valor FROM configuracoes WHERE chave = ?', (chave,))
        result = cursor.fetchone()
        return result['valor'] if result else default
    except:
        return default

def calcular_preco_pacote(codigo_pacote):
    """Calcula preço do pacote baseado em pré-venda"""
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''
        SELECT preco_normal, preco_pre_venda, status,
               data_pre_venda_inicio, data_pre_venda_fim
        FROM pacotes WHERE codigo = ?
    ''', (codigo_pacote,))
    
    pacote = cursor.fetchone()
    
    if not pacote:
        # Preço padrão baseado no tipo
        if codigo_pacote.upper() == 'GOSPEL':
            return float(get_config('preco_gospel', '200'))
        return float(get_config('preco_nacional', '25'))
    
    # Verificar se está em pré-venda
    hoje = datetime.now().date()
    if (pacote['status'] == 'pre_venda' and 
        pacote['data_pre_venda_inicio'] and 
        pacote['data_pre_venda_fim']):
        
        try:
            inicio = datetime.fromisoformat(pacote['data_pre_venda_inicio']).date()
            fim = datetime.fromisoformat(pacote['data_pre_venda_fim']).date()
            
            if inicio <= hoje <= fim:
                return float(pacote['preco_pre_venda'])
        except:
            pass
    
    return float(pacote['preco_normal'])

def aplicar_regras_negocio(pacotes):
    """Aplica regras de negócio (teto R$ 500, Gospel separado)"""
    
    # Separar Gospel de outros
    gospel_pacotes = [p for p in pacotes if p.upper() == 'GOSPEL' or p.startswith('G-')]
    outros_pacotes = [p for p in pacotes if p not in gospel_pacotes]
    
    # Calcular preços
    valor_outros = sum(calcular_preco_pacote(p) for p in outros_pacotes)
    valor_gospel = len(gospel_pacotes) * float(get_config('preco_gospel', '200'))
    
    # Aplicar teto aos outros pacotes (não ao Gospel)
    teto = float(get_config('teto_maximo', '500'))
    valor_original_outros = valor_outros
    
    if valor_outros > teto:
        valor_outros = teto
        economia = valor_original_outros - teto
    else:
        economia = 0
    
    valor_total = valor_outros + valor_gospel
    
    return {
        'valor_total': valor_total,
        'valor_outros': valor_outros,
        'valor_gospel': valor_gospel,
        'economia': economia,
        'teto_aplicado': valor_original_outros > teto
    }

# ==========================================
# ROTAS PRINCIPAIS
# ==========================================

@app.route('/')
def index():
    """Página inicial - Status do servidor"""
    
    db = get_db()
    cursor = db.cursor()
    
    # Estatísticas
    cursor.execute('SELECT COUNT(*) as total FROM clientes')
    total_clientes = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as total FROM maquinas WHERE status = "ativo"')
    total_maquinas = cursor.fetchone()['total']
    
    cursor.execute('''
        SELECT COUNT(*) as total, COALESCE(SUM(valor_total), 0) as receita
        FROM transacoes 
        WHERE status = 'pago'
        AND DATE(criado_em) = DATE('now')
    ''')
    vendas_hoje = cursor.fetchone()
    
    cursor.execute('''
        SELECT COUNT(*) as total, COALESCE(SUM(valor_total), 0) as receita
        FROM transacoes 
        WHERE status = 'pago'
        AND strftime('%Y-%m', criado_em) = strftime('%Y-%m', 'now')
    ''')
    vendas_mes = cursor.fetchone()
    
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Guedes-Okê AUTO+ v1.0</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            }}
            h1 {{
                text-align: center;
                color: #333;
                margin-bottom: 10px;
                font-size: 36px;
            }}
            .subtitle {{
                text-align: center;
                color: #666;
                margin-bottom: 40px;
                font-size: 18px;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-bottom: 40px;
            }}
            .stat-card {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }}
            .stat-card.green {{
                background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
            }}
            .stat-card.blue {{
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            }}
            .stat-card.orange {{
                background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
            }}
            .stat-number {{
                font-size: 48px;
                font-weight: bold;
                margin-bottom: 10px;
            }}
            .stat-label {{
                font-size: 16px;
                opacity: 0.9;
            }}
            .status {{
                background: #28a745;
                color: white;
                padding: 15px 30px;
                border-radius: 10px;
                text-align: center;
                margin-bottom: 30px;
                font-size: 18px;
                font-weight: bold;
            }}
            .info-box {{
                background: #f8f9fa;
                border-left: 4px solid #667eea;
                padding: 20px;
                margin: 20px 0;
                border-radius: 5px;
            }}
            .info-box h3 {{
                margin-bottom: 10px;
                color: #333;
            }}
            .info-box p {{
                color: #666;
                line-height: 1.6;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎤 GUEDES-OKÊ AUTO+</h1>
            <p class="subtitle">Sistema Automático de Atualização de Karaokê</p>
            
            <div class="status">
                ✅ Servidor Online | Mercado Pago: {'Configurado ✓' if sdk else 'Aguardando Configuração'}
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">{total_clientes}</div>
                    <div class="stat-label">Clientes Cadastrados</div>
                </div>
                <div class="stat-card green">
                    <div class="stat-number">{total_maquinas}</div>
                    <div class="stat-label">Máquinas Ativas</div>
                </div>
                <div class="stat-card blue">
                    <div class="stat-number">{vendas_hoje['total']}</div>
                    <div class="stat-label">Vendas Hoje</div>
                </div>
                <div class="stat-card orange">
                    <div class="stat-number">R$ {vendas_mes['receita']:.2f}</div>
                    <div class="stat-label">Receita do Mês</div>
                </div>
            </div>
            
            <div class="info-box">
                <h3>📡 Endpoints Disponíveis</h3>
                <p>
                    <strong>• POST /api/diagnostico</strong> - Cliente envia diagnóstico<br>
                    <strong>• POST /webhook/mercadopago</strong> - Webhook do Mercado Pago<br>
                    <strong>• GET /admin</strong> - Painel administrativo<br>
                    <strong>• GET /pagamento/[machine_id]</strong> - Página de pagamento
                </p>
            </div>
            
            <div class="info-box">
                <h3>ℹ️ Informações do Sistema</h3>
                <p>
                    <strong>Versão:</strong> 1.0.0<br>
                    <strong>Porta:</strong> {PORT}<br>
                    <strong>Debug:</strong> {'Ativado' if DEBUG else 'Desativado'}<br>
                    <strong>Última atualização:</strong> 18/12/2025
                </p>
            </div>
        </div>
    </body>
    </html>
    '''
    
    return html

@app.route('/api/diagnostico', methods=['POST'])
def api_diagnostico():
    """
    Cliente envia diagnóstico e recebe instruções
    """
    try:
        dados = request.get_json()
        
        machine_id = dados.get('machine_id')
        ultimo_nacional = dados.get('ultimo_nacional', '')
        ultimo_internacional = dados.get('ultimo_internacional', '')
        ultimo_gospel = dados.get('ultimo_gospel', '')
        tipo_sistema = dados.get('tipo_sistema', 'windows')
        
        # Registrar acesso
        registrar_log(
            'DIAGNOSTICO', 
            'Sistema', 
            f'Diagnóstico recebido de {machine_id}',
            json.dumps(dados),
            machine_id,
            request.remote_addr
        )
        
        # Atualizar/criar máquina
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT * FROM maquinas WHERE machine_id = ?', (machine_id,))
        maquina = cursor.fetchone()
        
        extensao = '.mp4' if tipo_sistema == 'android' else '.agb'
        
        if maquina:
            # Atualizar
            cursor.execute('''
                UPDATE maquinas 
                SET ultimo_nacional = ?, 
                    ultimo_internacional = ?,
                    ultimo_gospel = ?,
                    tipo_sistema = ?,
                    extensao = ?,
                    ultimo_acesso = CURRENT_TIMESTAMP
                WHERE machine_id = ?
            ''', (ultimo_nacional, ultimo_internacional, ultimo_gospel, 
                  tipo_sistema, extensao, machine_id))
            db.commit()
        else:
            # Primeira vez - precisa cadastro
            return jsonify({
                'status': 'novo_cliente',
                'message': 'Máquina não cadastrada',
                'action': 'cadastro_necessario',
                'url_cadastro': f'/cadastro/{machine_id}'
            })
        
        # TODO: Implementar lógica de cálculo de pacotes faltantes
        # Por enquanto, retorna exemplo
        pacotes_faltantes = ['41C', '41D', '41E']
        
        if not pacotes_faltantes:
            return jsonify({
                'status': 'atualizado',
                'message': 'Sistema já está atualizado!'
            })
        
        # Calcular preços
        calculos = aplicar_regras_negocio(pacotes_faltantes)
        
        return jsonify({
            'status': 'pacotes_disponiveis',
            'pacotes': pacotes_faltantes,
            'valor_total': calculos['valor_total'],
            'economia': calculos['economia'],
            'url_pagamento': f'/pagamento/{machine_id}',
            'detalhes': calculos
        })
        
    except Exception as e:
        logger.error(f"Erro no diagnóstico: {e}")
        return jsonify({
            'status': 'erro',
            'message': str(e)
        }), 500

@app.route('/pagamento/<machine_id>')
def pagina_pagamento(machine_id):
    """Página de pagamento para o cliente"""
    
    # TODO: Gerar página HTML com SDK do Mercado Pago
    # similar ao que está no arquivo sistema_pagamento_pagseguro.py
    
    return f'''
    <h1>Página de Pagamento</h1>
    <p>Machine ID: {machine_id}</p>
    <p>EM DESENVOLVIMENTO - Integração Mercado Pago</p>
    '''

@app.route('/webhook/mercadopago', methods=['POST'])
def webhook_mercadopago():
    """
    Webhook do Mercado Pago
    Recebe notificações de pagamento aprovado
    """
    try:
        dados = request.get_json() or {}
        headers = dict(request.headers)
        
        logger.info(f"📨 Webhook recebido do Mercado Pago")
        logger.info(f"Dados: {json.dumps(dados)}")
        
        # Mercado Pago envia: {"type": "payment", "data": {"id": "123456"}}
        if dados.get('type') == 'payment' and sdk:
            payment_id = dados['data']['id']
            
            # Buscar detalhes do pagamento na API do Mercado Pago
            payment = sdk.payment().get(payment_id)
            payment_info = payment.get("response", {})
            
            logger.info(f"Payment Status: {payment_info.get('status')}")
            
            if payment_info.get('status') == 'approved':
                # Pagamento aprovado!
                external_ref = payment_info.get('external_reference', '')
                
                db = get_db()
                cursor = db.cursor()
                
                # Atualizar transação
                cursor.execute('''
                    UPDATE transacoes 
                    SET status = 'pago',
                        payment_id = ?,
                        tipo_pagamento = ?,
                        pago_em = CURRENT_TIMESTAMP
                    WHERE external_reference = ?
                      AND status = 'pendente'
                ''', (payment_id, payment_info.get('payment_type_id', ''), external_ref))
                
                # Buscar transação para criar liberação
                cursor.execute('''
                    SELECT id, machine_id, pacotes_json, tipo_arquivo
                    FROM transacoes
                    WHERE payment_id = ?
                ''', (payment_id,))
                
                transacao = cursor.fetchone()
                
                if transacao:
                    # Criar liberação
                    cursor.execute('''
                        INSERT INTO liberacoes 
                        (machine_id, transacao_id, pacotes_liberados, tipo_arquivo)
                        VALUES (?, ?, ?, ?)
                    ''', (transacao['machine_id'], transacao['id'], 
                          transacao['pacotes_json'], transacao['tipo_arquivo']))
                    
                    db.commit()
                    
                    # Registrar log
                    registrar_log(
                        'PAGAMENTO',
                        'Mercado Pago',
                        f'Pagamento aprovado: {payment_id}',
                        json.dumps(payment_info),
                        transacao['machine_id']
                    )
                    
                    logger.info(f"✅ Pagamento {payment_id} processado e liberado!")
        
        return jsonify({'status': 'ok'}), 200
        
    except Exception as e:
        logger.error(f"❌ Erro no webhook: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/admin')
def admin():
    """Painel administrativo simplificado"""
    
    db = get_db()
    cursor = db.cursor()
    
    # Últimas transações
    cursor.execute('''
        SELECT t.*, m.apelido, m.machine_id
        FROM transacoes t
        LEFT JOIN maquinas m ON t.machine_id = m.machine_id
        ORDER BY t.criado_em DESC
        LIMIT 20
    ''')
    transacoes = cursor.fetchall()
    
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin - Guedes-Okê</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial; padding: 20px; }
            table { width: 100%; border-collapse: collapse; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #667eea; color: white; }
            .pago { background: #d4edda; }
            .pendente { background: #fff3cd; }
        </style>
    </head>
    <body>
        <h1>📊 Painel Admin - Últimas Transações</h1>
        <table>
            <tr>
                <th>Data</th>
                <th>Machine ID</th>
                <th>Apelido</th>
                <th>Valor</th>
                <th>Status</th>
                <th>Pagamento ID</th>
            </tr>
    '''
    
    for t in transacoes:
        status_class = 'pago' if t['status'] == 'pago' else 'pendente'
        html += f'''
            <tr class="{status_class}">
                <td>{t['criado_em'][:16]}</td>
                <td>{t['machine_id'][:12]}...</td>
                <td>{t['apelido'] or '-'}</td>
                <td>R$ {t['valor_total']:.2f}</td>
                <td>{t['status'].upper()}</td>
                <td>{t['payment_id'] or '-'}</td>
            </tr>
        '''
    
    html += '''
        </table>
    </body>
    </html>
    '''
    
    return html

# ==========================================
# INICIALIZAÇÃO
# ==========================================

if __name__ == '__main__':
    # Inicializar banco
    init_db()
    
    # Log de inicialização
    logger.info("=" * 70)
    logger.info("🎤 GUEDES-OKÊ AUTO+ SERVIDOR v1.0.0")
    logger.info("=" * 70)
    logger.info(f"Porta: {PORT}")
    logger.info(f"Debug: {DEBUG}")
    logger.info(f"Mercado Pago: {'✅ Configurado' if sdk else '❌ Não configurado'}")
    logger.info("=" * 70)
    
    # Iniciar servidor
    app.run(host='0.0.0.0', port=PORT, debug=DEBUG)
