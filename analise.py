from db_conn import connect_with_dns_fallback, get_database_url

def buscar_melhor_custo():
    try:
        conn = connect_with_dns_fallback(get_database_url())
        cur = conn.cursor()

        item_busca = input("\n🔎 Digite o item ou serviço para comparar preços: ").strip()

        # SQL Neutro: Busca o menor valor para qualquer categoria de ativo
        query = """
            SELECT p.item_descricao, p.valor_cotado, p.fornecedor, v.modelo
            FROM public.pesquisas_precos p
            JOIN public.veiculos v ON p.veiculo_id = v.id
            WHERE p.item_descricao ILIKE %s
            ORDER BY p.valor_cotado ASC
            LIMIT 1;
        """
        
        cur.execute(query, (f'%{item_busca}%',))
        resultado = cur.fetchone()

        if resultado:
            print("\n" + "🏆" * 40)
            print(f"   MELHOR COTAÇÃO: {resultado[0].upper()}")
            print("   " + "-" * 34)
            print(f"   💰 Valor Mínimo: R$ {resultado[1]:,.2f}")
            print(f"   🏢 Fornecedor:   {resultado[2]}")
            print(f"   📦 Referência:     {resultado[3]}")
            print("🏆" * 40)
        else:
            print(f"\nℹ️ Nenhuma cotação localizada para '{item_busca}'.")

        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Falha na análise de mercado: {e}")

if __name__ == "__main__":
    buscar_melhor_custo()