import os
import dns.resolver
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Host e Service URI oficiais da Aiven (Fallback para nuvem)
AIVEN_HOST = "saas-frotas-db-thallyskt-455c.c.aivencloud.com"
DEFAULT_SERVICE_URI = (
    "postgres://avnadmin:AVNS_CiKhZ4tQMjyvcoYg9uD@saas-frotas-db-thallyskt-455c.c.aivencloud.com:28757/defaultdb?sslmode=require"
)

def get_database_url():
    """Prioriza o banco local do restaurante, depois tenta a nuvem."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    return DEFAULT_SERVICE_URI

def connect_with_dns_fallback(url=None):
    """Lógica híbrida: Localhost ou Nuvem com DNS de segurança."""
    if url is None:
        url = get_database_url()

    # 1. TENTA CONEXÃO LOCAL (Sem DNS Externo)
    if "localhost" in url or "127.0.0.1" in url:
        try:
            print("🏠 Conectando ao Banco Local (Thakau Restaurante)...")
            # Removemos o prefixo postgresql:// se existir para o psycopg2 não reclamar
            return psycopg2.connect(url.replace("postgresql://", "postgres://"))
        except Exception as e:
            print(f"❌ Erro no banco local: {e}")
            print("🔄 Tentando fallback para a nuvem...")
            url = DEFAULT_SERVICE_URI 

    # 2. TENTA CONEXÃO NUVEM (Com DNS Externo do Google)
    host = url.split("@")[1].split(":")[0]
    override = os.getenv("DB_HOST_OVERRIDE", "").strip()
    if override:
        url = url.replace(host, override)
        host = override

    try:
        print("🌐 [Diagnóstico] Consultando Google DNS para a Nuvem...")
        resolver = dns.resolver.Resolver()
        resolver.nameservers = ['8.8.8.8', '8.8.4.4']
        resposta = resolver.resolve(host, 'A')
        ip_real = resposta[0].to_text()
        
        url_direta = url.replace(host, ip_real).replace("postgresql://", "postgres://")
        print(f"🔌 Conectando via IP Direto: {ip_real}")
        return psycopg2.connect(url_direta)

    except Exception as e:
        print(f"⚠️ Aviso: Falha na rota direta ({e}). Tentando padrão...")
        try:
            return psycopg2.connect(url.replace("postgresql://", "postgres://"))
        except Exception as e2:
            raise ConnectionError(f"Falha total de conexão: {e2}")

# BLOCO DE TESTE
if __name__ == "__main__":
    try:
        print("Iniciando teste de conexão...")
        conexao = connect_with_dns_fallback() 
        if conexao:
            print("✅ SUCESSO: Thakau.inc conectada ao banco!")
            cursor = conexao.cursor()
            cursor.execute("SELECT numero_mesa FROM mesas;")
            mesas = cursor.fetchall()
            print(f"📍 Mesas encontradas no banco: {mesas}")
            cursor.close()
            conexao.close()
    except Exception as e:
        print(f"❌ ERRO de conexão: {e}")