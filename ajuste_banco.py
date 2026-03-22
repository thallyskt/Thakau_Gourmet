from db_conn import connect_with_dns_fallback, get_database_url

def configurar_ambiente_saas():
    try:
        conn = connect_with_dns_fallback(get_database_url())
        cur = conn.cursor()
        
        print("🛠️  Iniciando configuração do Esqueleto Neutro na Aiven...")

        # 1. Ajuste da Tabela de Departamentos (Antigas Secretarias)
        # O ON CONFLICT garante que não duplique se você rodar o script várias vezes
        setores = [
            (1, 'Departamento A'),
            (2, 'Departamento B'),
            (3, 'Departamento C'),
            (4, 'Departamento D')
        ]
        
        for id_setor, nome in setores:
            cur.execute("""
                INSERT INTO public.secretarias (id, nome) 
                VALUES (%s, %s) 
                ON CONFLICT (id) DO UPDATE SET nome = EXCLUDED.nome;
            """, (id_setor, nome))
        
        # 2. Garantir que a coluna 'tipo' (Categoria) existe na tabela de ativos
        # Isso evita erros de 'column "tipo" does not exist'
        try:
            cur.execute("ALTER TABLE public.veiculos ADD COLUMN IF NOT EXISTS tipo VARCHAR(50);")
            print("✅ Coluna 'tipo' verificada/adicionada com sucesso.")
        except Exception as e:
            print(f"⚠️  Aviso na coluna tipo: {e}")
            conn.rollback() # Limpa o erro se a coluna já existir de outra forma
            cur = conn.cursor()

        conn.commit()
        print("\n" + "⭐" * 40)
        print("   AMBIENTE CONFIGURADO COM SUCESSO!")
        print("   Seu SaaS está pronto para uso Geral.")
        print("⭐" * 40)
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Erro crítico na configuração: {e}")

if __name__ == "__main__":
    configurar_ambiente_saas()