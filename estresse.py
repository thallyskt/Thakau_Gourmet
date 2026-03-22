from db_conn import connect_with_dns_fallback, get_database_url

# Lista de dados neutros (Estrutura completa para o SaaS de prateleira)
# Identificadores com no máximo 10 caracteres (limite da coluna placa no banco)
dados_teste = [
    ("Gerador Industrial 01", "GER-001", 1, "Manutenção Preventiva", 1250.00, "TecnoPower", "Máquina"),
    ("Ar Condicionado Central", "AC-220V", 1, "Carga de Gás", 450.00, "Frio & Cia", "Infraestrutura"),
    ("Servidor Dell R740", "SRV-DELL01", 2, "Disco SSD 1TB", 850.00, "InfraStore", "Eletrônico"),
    ("Notebook HP Pavilion", "HP-G4-TH", 2, "Upgrade de RAM", 350.00, "TechParts", "Eletrônico"),
    ("Caminhão de Entrega", "LOG-1001", 3, "Pneu Dianteiro", 1100.00, "Rodas & Cia", "Pesado"),
    ("Empilhadeira Elétrica", "EMP-202", 3, "Bateria Tracionária", 2500.00, "LogiForce", "Máquina"),
    ("Plotter de Impressão", "PLT-ADM", 4, "Cabeça de Impressão", 1500.00, "PrintMax", "Eletrônico"),
    ("Cafeteira Industrial", "CAF-VIP", 4, "Resistência Térmica", 120.00, "Service Express", "Outros"),
]

conn = None
cur = None

try:
    # Conexão via db_conn (DNS fallback + URI centralizada)
    conn = connect_with_dns_fallback(get_database_url())
    cur = conn.cursor()
    print("🚀 Iniciando carga de dados em massa (Modo SaaS Neutro)...")

    for modelo, placa, sec_id, peca, valor, fornecedor, categoria in dados_teste:
        # 1. Inserção do Ativo (Tabela veiculos)
        # O conflito (ON CONFLICT) evita erros se você rodar o script duas vezes
        query_ativo = """
            INSERT INTO veiculos (modelo, placa, secretaria_id, tipo) 
            VALUES (%s, %s, %s, %s) 
            ON CONFLICT (placa) DO UPDATE SET modelo = EXCLUDED.modelo, tipo = EXCLUDED.tipo 
            RETURNING id;
        """
        cur.execute(query_ativo, (modelo, placa, sec_id, categoria))
        v_id = cur.fetchone()[0]

        # 2. Inserção da Cotação (Tabela pesquisas_precos)
        query_preco = """
            INSERT INTO pesquisas_precos (veiculo_id, item_descricao, valor_cotado, fornecedor) 
            VALUES (%s, %s, %s, %s);
        """
        cur.execute(query_preco, (v_id, peca, valor, fornecedor))

    conn.commit()
    print(f"\n✅ SUCESSO! {len(dados_teste)} registros sincronizados com a nuvem Aiven.")

except Exception as e:
    print(f"❌ Erro no processo de estresse: {e}")

finally:
    if cur is not None:
        cur.close()
    if conn is not None:
        conn.close()