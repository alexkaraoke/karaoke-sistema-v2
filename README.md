# 🎤 GUEDES-OKÊ AUTO+ v1.0.0

Sistema Automático de Atualização de Karaokê com Mercado Pago

---

## 📋 DESCRIÇÃO

Sistema completo para gerenciamento de atualizações de karaokê com:

- ✅ Integração completa com **Mercado Pago**
- ✅ Suporte para **Windows (.agb)** e **Android (.mp4)**
- ✅ Gerenciamento de **clientes, máquinas e pacotes**
- ✅ Sistema de **planos** (Avulso, Créditos, Anual, Vitalício)
- ✅ Regras de negócio (teto R$ 500, Gospel separado, pré-venda)
- ✅ Deploy automatizado no **Render.com** (gratuito)
- ✅ Webhook do Mercado Pago funcionando
- ✅ Painel administrativo

---

## 🚀 DEPLOY NO RENDER.COM

### 1. Fazer Fork/Upload deste repositório

- Certifique-se que o repositório é **PUBLIC**
- Faça upload de todos os arquivos

### 2. Criar conta no Render.com

1. Acesse https://render.com
2. Clique em "Get Started for Free"
3. Faça login com GitHub

### 3. Criar Web Service

1. Clique em "New +"
2. Selecione "Web Service"
3. Conecte este repositório
4. Configure:
   - **Name:** karaoke-alex (ou outro nome)
   - **Region:** Oregon (US West)
   - **Branch:** main
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn sistema_pagamento_pagseguro:app`
   - **Instance Type:** Free

### 4. Configurar Variáveis de Ambiente

**IMPORTANTE:** Adicione as variáveis ANTES de fazer deploy!

Na seção "Environment Variables", adicione:

```
MERCADO_PAGO_ACCESS_TOKEN = seu-token-aqui
MERCADO_PAGO_PUBLIC_KEY = sua-chave-aqui
```

### 5. Deploy!

- Clique em "Create Web Service"
- Aguarde 2-5 minutos
- Servidor estará online quando mostrar "Live" em verde

---

## 🔑 CREDENCIAIS MERCADO PAGO

### Como Obter:

1. Acesse https://www.mercadopago.com.br/developers
2. Faça login
3. Vá em "Suas integrações"
4. Crie ou abra uma aplicação
5. Clique em **"Credenciais de produção"** (NÃO use teste!)
6. Copie:
   - **Access Token:** `APP_USR-...` (longo)
   - **Public Key:** `APP_USR-...` (curto)

### Configurar Webhook:

1. Na mesma página de credenciais
2. Vá em "Webhooks"
3. Adicione URL: `https://seu-app.onrender.com/webhook/mercadopago`
4. Selecione evento: **"Pagamentos"**
5. Salve

---

## 📁 ESTRUTURA DO PROJETO

```
karaoke-sistema/
├── sistema_pagamento_pagseguro.py  # Servidor principal
├── requirements.txt                 # Dependências Python
├── render.yaml                      # Config automática Render
├── .env.example                     # Exemplo de variáveis
├── README.md                        # Este arquivo
└── .gitignore                       # Arquivos ignorados
```

---

## 🧪 TESTAR LOCALMENTE

### 1. Instalar dependências:

```bash
pip install -r requirements.txt
```

### 2. Configurar variáveis:

```bash
# Copiar exemplo
cp .env.example .env

# Editar .env com suas credenciais
```

### 3. Rodar servidor:

```bash
python sistema_pagamento_pagseguro.py
```

### 4. Acessar:

```
http://localhost:8000
```

---

## 📡 ENDPOINTS

### Principais:

- `GET /` - Página inicial com estatísticas
- `POST /api/diagnostico` - Cliente envia diagnóstico
- `POST /webhook/mercadopago` - Webhook do Mercado Pago
- `GET /admin` - Painel administrativo
- `GET /pagamento/<machine_id>` - Página de pagamento

---

## 💳 FLUXO DE PAGAMENTO

```
1. Cliente conecta → Envia diagnóstico
2. Servidor calcula pacotes faltantes
3. Gera link de pagamento Mercado Pago
4. Cliente paga (PIX/Cartão)
5. Mercado Pago notifica webhook
6. Servidor libera download
7. Cliente baixa e instala automaticamente
```

---

## 📊 BANCO DE DADOS

Sistema usa **SQLite** (arquivo `karaoke.db`) com tabelas:

- `clientes` - Dados dos clientes
- `maquinas` - Máquinas cadastradas
- `pacotes` - Catálogo de pacotes
- `transacoes` - Vendas e pagamentos
- `liberacoes` - Downloads liberados
- `logs` - Auditoria completa
- `configuracoes` - Configurações do sistema

---

## 🔧 CONFIGURAÇÕES

Valores padrão (podem ser alterados no banco):

- **Teto máximo:** R$ 500 (não inclui Gospel)
- **Gospel:** R$ 200 (sempre separado)
- **Nacional:** R$ 25 (R$ 15 em pré-venda)
- **Internacional:** R$ 25 (R$ 15 em pré-venda)

---

## 🆘 TROUBLESHOOTING

### Servidor retorna 503:

- **Causa:** Servidor hibernou (plano free)
- **Solução:** Aguarde 30 segundos e tente novamente

### Build failed:

- Verifique se todos os arquivos estão no GitHub
- Confira `requirements.txt`
- Veja logs no Render

### Webhook não funciona:

- Verifique URL (deve ter HTTPS)
- Confirme que webhook está salvo no Mercado Pago
- Use **credenciais de PRODUÇÃO**

### Erro de credenciais:

- Confirme que adicionou as variáveis no Render
- Use Access Token completo (começa com `APP_USR-`)
- NÃO use credenciais de teste

---

## 📝 LOGS

Ver logs em tempo real no Render:

1. Entre no seu serviço
2. Clique em "Logs" no menu lateral
3. Veja logs em tempo real

---

## 🔒 SEGURANÇA

- ✅ Credenciais em variáveis de ambiente
- ✅ Logs de todas as ações
- ✅ Validação de webhooks
- ✅ Machine ID único por máquina

---

## 📞 SUPORTE

- **GitHub:** https://github.com/alexkaraoke
- **Render Docs:** https://render.com/docs
- **Mercado Pago Docs:** https://www.mercadopago.com.br/developers/pt/docs

---

## 📄 LICENÇA

Uso privado - Alex (Guedes-Okê)

---

## 🎯 PRÓXIMAS FEATURES

- [ ] Importar catálogo de músicas (Excel)
- [ ] Painel Master completo
- [ ] Sistema de créditos e planos
- [ ] Notificações WhatsApp
- [ ] Relatórios avançados

---

**Versão:** 1.0.0  
**Última atualização:** 18/12/2025  
**Desenvolvido com ❤️ por Claude + Alex**

🎤 **GUEDES-OKÊ AUTO+ - Do caos à ordem!** ✨
