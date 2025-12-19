# 🔧 COMANDOS ÚTEIS - GUEDES-OKÊ AUTO+

Referência rápida de comandos para desenvolvimento e deploy.

---

## 🐍 PYTHON / DESENVOLVIMENTO LOCAL

### Criar ambiente virtual:
```bash
python -m venv venv
```

### Ativar ambiente virtual:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Instalar dependências:
```bash
pip install -r requirements.txt
```

### Rodar servidor local:
```bash
python sistema_pagamento_pagseguro.py
```

### Rodar com Gunicorn (produção):
```bash
gunicorn sistema_pagamento_pagseguro:app
```

### Testar servidor:
```bash
# Local
python testar_servidor.py

# Remoto
python testar_servidor.py https://karaoke-alex.onrender.com
```

---

## 📦 GIT / GITHUB

### Clonar repositório:
```bash
git clone https://github.com/alexkaraoke/karaoke-sistema.git
cd karaoke-sistema
```

### Ver status:
```bash
git status
```

### Adicionar arquivos:
```bash
# Todos
git add .

# Específico
git add sistema_pagamento_pagseguro.py
```

### Commit:
```bash
git commit -m "Descrição da mudança"
```

### Enviar para GitHub:
```bash
git push origin main
```

### Atualizar do GitHub:
```bash
git pull origin main
```

---

## 🚀 RENDER.COM

### URLs importantes:

**Dashboard:**
```
https://dashboard.render.com
```

**Logs do serviço:**
```
https://dashboard.render.com/web/[seu-service-id]/logs
```

**Settings:**
```
https://dashboard.render.com/web/[seu-service-id]/settings
```

### Ver logs em tempo real:

1. Entre no Dashboard do Render
2. Clique no seu serviço
3. Vá em "Logs" no menu lateral
4. Logs atualizam automaticamente

### Forçar novo deploy:

**Método 1:** Push no GitHub (automático)

**Método 2:** Manual no Render
1. Entre no serviço
2. Clique em "Manual Deploy"
3. Selecione "Clear build cache & deploy"

### Variáveis de ambiente:

```bash
# Adicionar/Editar
1. Settings → Environment
2. Add Environment Variable
3. Key: MERCADO_PAGO_ACCESS_TOKEN
4. Value: [seu token]
5. Save Changes
```

---

## 💳 MERCADO PAGO

### URLs importantes:

**Dashboard:**
```
https://www.mercadopago.com.br/developers/panel
```

**Credenciais:**
```
https://www.mercadopago.com.br/developers/panel/credentials
```

**Webhooks:**
```
https://www.mercadopago.com.br/developers/panel/webhooks
```

### Testar webhook:

```bash
curl -X POST https://seu-app.onrender.com/webhook/mercadopago \
  -H "Content-Type: application/json" \
  -d '{"type":"payment","data":{"id":"123456"}}'
```

---

## 🗄️ BANCO DE DADOS (SQLite)

### Ver banco localmente:

```bash
# Instalar SQLite browser (Windows)
# Ou usar: https://sqlitebrowser.org/

# Via linha de comando
sqlite3 karaoke.db
```

### Comandos SQL úteis:

```sql
-- Ver tabelas
.tables

-- Ver estrutura
.schema clientes

-- Consultas
SELECT * FROM clientes LIMIT 10;
SELECT * FROM transacoes WHERE status = 'pago';
SELECT COUNT(*) FROM maquinas;

-- Limpar dados de teste
DELETE FROM transacoes WHERE machine_id LIKE 'TESTE%';

-- Sair
.quit
```

---

## 🧪 TESTE DE APIs

### Usando curl:

**Teste de diagnóstico:**
```bash
curl -X POST http://localhost:8000/api/diagnostico \
  -H "Content-Type: application/json" \
  -d '{
    "machine_id": "TESTE-123",
    "ultimo_nacional": "40E",
    "ultimo_internacional": "20B",
    "ultimo_gospel": "",
    "tipo_sistema": "windows"
  }'
```

**Teste de webhook:**
```bash
curl -X POST http://localhost:8000/webhook/mercadopago \
  -H "Content-Type: application/json" \
  -d '{
    "type": "payment",
    "data": {"id": "123456"}
  }'
```

### Usando Python:

```python
import requests

# Diagnóstico
response = requests.post('http://localhost:8000/api/diagnostico', json={
    'machine_id': 'TESTE-123',
    'ultimo_nacional': '40E'
})
print(response.json())
```

---

## 📊 MONITORAMENTO

### Ver logs do servidor:

**Local:**
```bash
# Logs aparecem no terminal onde rodou o servidor
```

**Render:**
```bash
# Via dashboard ou CLI
render logs -f
```

### Verificar se servidor está online:

```bash
# Simples
curl https://seu-app.onrender.com/

# Com detalhes
curl -v https://seu-app.onrender.com/
```

---

## 🔐 SEGURANÇA

### Gerar SECRET_KEY:

```python
import secrets
print(secrets.token_hex(32))
```

### Verificar variáveis de ambiente:

```bash
# Local
echo $MERCADO_PAGO_ACCESS_TOKEN

# Python
python -c "import os; print(os.environ.get('MERCADO_PAGO_ACCESS_TOKEN', 'NAO_DEFINIDO'))"
```

---

## 📝 BACKUP

### Backup do banco:

```bash
# Copiar arquivo
cp karaoke.db karaoke_backup_$(date +%Y%m%d).db

# Ou exportar SQL
sqlite3 karaoke.db .dump > backup.sql
```

### Restaurar backup:

```bash
# De arquivo
cp karaoke_backup_20251218.db karaoke.db

# De SQL
sqlite3 karaoke.db < backup.sql
```

---

## 🔄 ATUALIZAÇÃO RÁPIDA

### Fluxo completo:

```bash
# 1. Fazer mudanças no código

# 2. Testar localmente
python testar_servidor.py

# 3. Commit
git add .
git commit -m "Descrição"

# 4. Push (deploy automático)
git push origin main

# 5. Aguardar 2-3 minutos

# 6. Verificar
curl https://seu-app.onrender.com/
```

---

## 🆘 TROUBLESHOOTING

### Servidor não inicia:

```bash
# Ver logs completos
render logs

# Testar localmente
python sistema_pagamento_pagseguro.py

# Verificar dependências
pip install -r requirements.txt
```

### Erro de importação:

```bash
# Verificar se módulo está instalado
pip list | grep mercadopago

# Reinstalar
pip install mercadopago==2.2.3
```

### Banco não cria:

```bash
# Deletar e recriar
rm karaoke.db
python sistema_pagamento_pagseguro.py
```

---

## 📚 REFERÊNCIAS

- **Flask:** https://flask.palletsprojects.com/
- **Mercado Pago SDK:** https://github.com/mercadopago/sdk-python
- **Render Docs:** https://render.com/docs
- **SQLite:** https://www.sqlite.org/docs.html
- **Gunicorn:** https://docs.gunicorn.org/

---

**💡 DICA:** Salve este arquivo! Você vai usar muito!

---

**Versão:** 1.0.0  
**Última atualização:** 18/12/2025
