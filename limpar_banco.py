from db_conn import connect_with_dns_fallback, get_database_url

def limpar_dados_antigos():
    try:
        conn = connect_with_dns_fallback(get_database_url())
        cur = conn.cursor()
        
        print("🧹 Limpando dados antigos do banco...")
        
        # O comando TRUNCATE apaga tudo e reinicia os IDs (o CASCADE limpa as tabelas ligadas)
        cur.execute("TRUNCATE TABLE public.pesquisas_precos, public.veiculos RESTART IDENTITY CASCADE;")
        
        conn.commit()
        print("✨ Banco de dados limpo e pronto para o novo Esqueleto Neutro!")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Erro ao limpar: {e}")

if __name__ == "__main__":
    limpar_dados_antigos()