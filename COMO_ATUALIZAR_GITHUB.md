# 📤 GUIA: COMO ATUALIZAR ARQUIVOS NO GITHUB

Este guia ensina como **substituir** os arquivos do seu repositório GitHub pelos novos arquivos.

---

## 🎯 OBJETIVO

Substituir o conteúdo atual do repositório `karaoke-sistema` pelos arquivos completos com integração do Mercado Pago.

---

## 📋 MÉTODO 1: UPLOAD DIRETO (MAIS FÁCIL)

### Passo 1: Acessar seu repositório

1. Entre no GitHub: https://github.com/alexkaraoke
2. Clique no repositório: **karaoke-sistema**
3. Você verá a lista de arquivos atual

### Passo 2: Deletar arquivos antigos

Para cada arquivo que você quer substituir:

1. Clique no arquivo (ex: `sistema_pagamento_pagseguro.py`)
2. Clique no ícone de **lixeira** (🗑️) no canto superior direito
3. Role até o final e clique em **"Commit changes"**
4. Clique em **"Commit changes"** novamente na janela que abrir

**Repita para todos os arquivos que serão atualizados:**
- `sistema_pagamento_pagseguro.py`
- `requirements.txt`
- `render.yaml`

### Passo 3: Fazer upload dos novos arquivos

1. No repositório, clique em **"Add file"** → **"Upload files"**
2. Arraste TODOS os novos arquivos:
   - `sistema_pagamento_pagseguro.py`
   - `requirements.txt`
   - `render.yaml`
   - `.env.example`
   - `.gitignore`
   - `README.md`
   - `testar_servidor.py`
3. Escreva uma mensagem: `"Atualização completa - Integração Mercado Pago"`
4. Clique em **"Commit changes"**

### Passo 4: Verificar

1. Volte à página principal do repositório
2. Confira se todos os arquivos foram atualizados
3. Clique em cada arquivo para ver o conteúdo

---

## 📋 MÉTODO 2: EDITAR ONLINE (ARQUIVO POR ARQUIVO)

### Para cada arquivo:

1. Clique no arquivo no GitHub
2. Clique no ícone de **lápis** (✏️) "Edit this file"
3. **Selecione todo o conteúdo** (Ctrl+A / Cmd+A)
4. **Delete** tudo
5. **Cole** o novo conteúdo
6. Role até o final
7. Clique em **"Commit changes"**
8. Clique em **"Commit changes"** novamente

---

## 📋 MÉTODO 3: USANDO GIT (PARA AVANÇADOS)

```bash
# 1. Clonar repositório
git clone https://github.com/alexkaraoke/karaoke-sistema.git
cd karaoke-sistema

# 2. Substituir arquivos
# (copie os novos arquivos para esta pasta)

# 3. Adicionar alterações
git add .

# 4. Commit
git commit -m "Atualização completa - Mercado Pago integrado"

# 5. Enviar para GitHub
git push origin main
```

---

## ✅ VERIFICAÇÃO FINAL

Após atualizar, confira:

- [ ] Arquivo `sistema_pagamento_pagseguro.py` foi atualizado
- [ ] Arquivo `requirements.txt` tem `mercadopago==2.2.3`
- [ ] Arquivo `render.yaml` existe
- [ ] Arquivo `.gitignore` existe
- [ ] README.md está completo

---

## 🚀 DEPOIS DE ATUALIZAR

### Se você JÁ tem deploy no Render:

1. Render detecta mudanças automaticamente
2. Faz novo build em ~2 minutos
3. Servidor atualiza sozinho!

### Se NÃO tem deploy ainda:

1. Siga as instruções do README.md
2. Seção "DEPLOY NO RENDER.COM"
3. Crie o Web Service

---

## 🆘 PROBLEMAS COMUNS

### "Não encontro o botão de editar"

- **Solução:** Você precisa estar logado no GitHub
- Verifique se está na sua conta

### "Erro ao fazer commit"

- **Solução:** Escreva uma mensagem descritiva
- Não deixe o campo em branco

### "Arquivo não aparece"

- **Solução:** Atualize a página (F5)
- Aguarde alguns segundos

### "Upload falhou"

- **Solução:** Tente um arquivo por vez
- Verifique tamanho (max 25MB)

---

## 💡 DICAS

✅ **Faça backup** dos arquivos antigos antes de deletar  
✅ **Teste localmente** antes de fazer deploy  
✅ **Leia o README.md** completo  
✅ **Não suba o arquivo .env** (só o .env.example)  

---

## 📞 PRECISA DE AJUDA?

- Veja o README.md do repositório
- Consulte a documentação do GitHub
- Teste com um repositório privado primeiro

---

**Última atualização:** 18/12/2025  
**Versão:** 1.0.0
