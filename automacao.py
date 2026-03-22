from db_conn import connect_with_dns_fallback, get_database_url

URL_MESTRE = get_database_url()

def ver_precos():
    conn = None
    cur = None
    try:
        # Dica: Sempre use o replace para garantir compatibilidade com a biblioteca psycopg2
        conn = connect_with_dns_fallback(URL_MESTRE)
        cur = conn.cursor()

        print("\n" + "="*60)
        print("   SISTEMA DE GESTÃO DE ATIVOS - RELATÓRIO DE CUSTOS")
        print("="*60)

        # SQL Neutro: Onde 'v' agora representa o ATIVO e 'p' a COTAÇÃO
        query = """
            SELECT v.modelo, v.placa, p.item_descricao, p.valor_cotado, p.fornecedor
            FROM public.veiculos v
            JOIN public.pesquisas_precos p ON v.id = p.veiculo_id
            ORDER BY p.valor_cotado ASC;
        """
        # Nota: Mantivemos os nomes das tabelas (veiculos) por enquanto para não quebrar 
        # o seu banco atual, mas os prints abaixo já são neutros.

        cur.execute(query)
        rows = cur.fetchall()
        
        if not rows:
            print("ℹ️ Nenhum registro encontrado na base de dados.")
        
        for row in rows:
            # Substituímos os ícones de carros por algo mais genérico (📦)
            print(f"📦 Ativo: {row[0]} [ID: {row[1]}]")
            print(f"🛠️ Item/Serviço: {row[2]}")
            print(f"💰 Valor: R$ {row[3]:,.2f}") # Adicionada vírgula para milhar
            print(f"🏢 Fornecedor: {row[4]}")
            print("-" * 40)
    except Exception as e:
        print(f"❌ Erro na extração de dados: {e}")
    finally:
        try:
            if cur is not None:
                cur.close()
        finally:
            if conn is not None:
                conn.close()

if __name__ == "__main__":
    ver_precos()