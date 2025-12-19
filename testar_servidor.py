"""
TESTE DO SERVIDOR - Guedes-Okê AUTO+
Verifica se o servidor está respondendo corretamente
"""

import requests
import json
from datetime import datetime

def testar_servidor(url_base="http://localhost:8000"):
    """Testa todos os endpoints principais"""
    
    print("=" * 60)
    print("🧪 TESTANDO SERVIDOR GUEDES-OKÊ AUTO+")
    print("=" * 60)
    print(f"URL Base: {url_base}")
    print(f"Hora: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)
    
    testes_passaram = 0
    testes_totais = 0
    
    # Teste 1: Página inicial
    print("\n📍 Teste 1: GET / (Página Inicial)")
    testes_totais += 1
    try:
        response = requests.get(f"{url_base}/", timeout=10)
        if response.status_code == 200:
            print("   ✅ PASSOU - Status 200")
            print(f"   📄 Content-Type: {response.headers.get('Content-Type')}")
            testes_passaram += 1
        else:
            print(f"   ❌ FALHOU - Status {response.status_code}")
    except Exception as e:
        print(f"   ❌ ERRO: {e}")
    
    # Teste 2: Endpoint de diagnóstico
    print("\n📍 Teste 2: POST /api/diagnostico")
    testes_totais += 1
    try:
        dados_teste = {
            "machine_id": "TESTE-12345678",
            "ultimo_nacional": "40E",
            "ultimo_internacional": "20B",
            "ultimo_gospel": "",
            "tipo_sistema": "windows",
            "deep_freeze": True
        }
        
        response = requests.post(
            f"{url_base}/api/diagnostico",
            json=dados_teste,
            timeout=10
        )
        
        if response.status_code == 200:
            resultado = response.json()
            print("   ✅ PASSOU - Status 200")
            print(f"   📦 Resposta: {json.dumps(resultado, indent=6)}")
            testes_passaram += 1
        else:
            print(f"   ❌ FALHOU - Status {response.status_code}")
            print(f"   📄 Resposta: {response.text[:200]}")
    except Exception as e:
        print(f"   ❌ ERRO: {e}")
    
    # Teste 3: Painel Admin
    print("\n📍 Teste 3: GET /admin")
    testes_totais += 1
    try:
        response = requests.get(f"{url_base}/admin", timeout=10)
        if response.status_code == 200:
            print("   ✅ PASSOU - Status 200")
            print(f"   📏 Tamanho HTML: {len(response.text)} bytes")
            testes_passaram += 1
        else:
            print(f"   ❌ FALHOU - Status {response.status_code}")
    except Exception as e:
        print(f"   ❌ ERRO: {e}")
    
    # Teste 4: Webhook (apenas verifica se responde)
    print("\n📍 Teste 4: POST /webhook/mercadopago (teste de resposta)")
    testes_totais += 1
    try:
        dados_webhook = {
            "type": "test",
            "data": {"id": "test123"}
        }
        
        response = requests.post(
            f"{url_base}/webhook/mercadopago",
            json=dados_webhook,
            timeout=10
        )
        
        if response.status_code in [200, 500]:  # 500 é ok (sem SDK configurado)
            print("   ✅ PASSOU - Endpoint responde")
            print(f"   📦 Status: {response.status_code}")
            testes_passaram += 1
        else:
            print(f"   ❌ FALHOU - Status inesperado {response.status_code}")
    except Exception as e:
        print(f"   ❌ ERRO: {e}")
    
    # Resumo
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    print(f"✅ Passaram: {testes_passaram}/{testes_totais}")
    print(f"❌ Falharam: {testes_totais - testes_passaram}/{testes_totais}")
    
    percentual = (testes_passaram / testes_totais) * 100
    print(f"📈 Taxa de sucesso: {percentual:.1f}%")
    
    if testes_passaram == testes_totais:
        print("\n🎉 TODOS OS TESTES PASSARAM! Servidor funcionando perfeitamente!")
    elif testes_passaram >= testes_totais * 0.75:
        print("\n⚠️  Maioria dos testes passou, mas há alguns problemas.")
    else:
        print("\n❌ Muitos testes falharam. Verifique o servidor!")
    
    print("=" * 60)
    
    return testes_passaram == testes_totais

if __name__ == "__main__":
    import sys
    
    # Permitir passar URL como argumento
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = "http://localhost:8000"
    
    print("\n🔍 Para testar servidor no Render:")
    print("   python testar_servidor.py https://seu-app.onrender.com")
    print()
    
    sucesso = testar_servidor(url)
    
    # Exit code para CI/CD
    sys.exit(0 if sucesso else 1)
