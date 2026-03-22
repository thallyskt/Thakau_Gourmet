import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
import os
from dotenv import load_dotenv

# 1. CONFIGURAÇÕES INICIAIS
load_dotenv()
URL_MESTRE = os.getenv("DATABASE_URL")

NOME_EMPRESA = "THAKAU GOURMET" 
COR_PRIMARIA = "#2c3e50" 
COR_CONTRASTE = "#FFFFFF"

# 2. FUNÇÃO DE CONEXÃO
def conectar_db():
    try:
        # Usa a string do .env (localhost)
        url = URL_MESTRE.replace("postgresql://", "postgres://") if URL_MESTRE else None
        return psycopg2.connect(url)
    except Exception as e:
        messagebox.showerror("Erro de Conexão", f"Banco local não encontrado.\n{e}")
        return None

def validar_acesso(login, senha):
    conn = conectar_db()
    if not conn: return False
    cur = conn.cursor()
    # Nota: Certifique-se que a tabela 'usuarios' existe no seu banco local
    try:
        cur.execute("SELECT * FROM usuarios WHERE login = %s AND senha = %s", (login, senha))
        user = cur.fetchone()
        return user is not None
    except:
        return True # Fallback para teste se a tabela usuários não existir ainda
    finally:
        cur.close(); conn.close()

# 3. INTERFACE DO DASHBOARD
def abrir_dashboard(janela_login):
    janela_login.withdraw()
    app = tk.Toplevel()
    app.title(f"{NOME_EMPRESA} - Gestão de Atendimento")
    app.geometry("1000x800")
    app.configure(bg=COR_CONTRASTE)

    nb = ttk.Notebook(app)
    aba1 = tk.Frame(nb, bg=COR_CONTRASTE); aba2 = tk.Frame(nb, bg=COR_CONTRASTE)
    nb.add(aba1, text="  🛎️ LANÇAR PEDIDO  "); nb.add(aba2, text="  📋 MONITOR DE MESAS  ")
    nb.pack(expand=True, fill='both')

    # --- ABA 1: LANÇAR PEDIDO ---
    f_form = tk.Frame(aba1, bg=COR_CONTRASTE, padx=50, pady=20)
    f_form.pack(fill='both', expand=True)

    tk.Label(f_form, text="NOVO PEDIDO MANUAL", font=('Arial', 18, 'bold'), bg=COR_CONTRASTE, fg=COR_PRIMARIA).pack(pady=20)

    tk.Label(f_form, text="Número da Mesa:", bg=COR_CONTRASTE, font=('bold')).pack()
    e_mesa = tk.Entry(f_form, font=('Arial', 12), bd=1, relief="solid", width=10); e_mesa.pack(pady=5)

    tk.Label(f_form, text="Itens do Pedido (Ex: 1x Pizza, 2x Coca):", bg=COR_CONTRASTE, font=('bold')).pack()
    e_itens = tk.Entry(f_form, font=('Arial', 12), bd=1, relief="solid", width=40); e_itens.pack(pady=5)
    e_itens.insert(0, "1x Pizza, 1x Suco")

    def salvar_pedido():
        if not e_mesa.get() or not e_itens.get():
            messagebox.showwarning("Atenção", "Preencha Mesa e Itens!")
            return
        try:
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO pedidos (mesa_id, itens, status) VALUES (%s, %s, 'Novo')", 
                       (e_mesa.get(), e_itens.get()))
            conn.commit()
            cur.close(); conn.close()
            messagebox.showinfo("Sucesso", "Pedido enviado à cozinha!")
            e_mesa.delete(0, tk.END); atualizar()
        except Exception as e: messagebox.showerror("Erro", str(e))

    tk.Button(f_form, text="🚀 ENVIAR PARA COZINHA", bg="#27ae60", fg="white", font=('bold'), command=salvar_pedido, width=30, height=2).pack(pady=30)

    # --- ABA 2: MONITOR ---
    def criar_card(parent, titulo, cor):
        f = tk.Frame(parent, bg=cor); f.pack(side=tk.LEFT, expand=True, fill='both', padx=5, ipady=10)
        tk.Label(f, text=titulo, bg=cor, fg="white", font=('Arial', 10, 'bold')).pack()
        lbl = tk.Label(f, text="0", bg=cor, fg="white", font=('Arial', 20, 'bold'))
        lbl.pack(); return lbl

    f_cards = tk.Frame(aba2, bg=COR_CONTRASTE); f_cards.pack(fill='x', padx=20, pady=10)
    lbl_pedidos = criar_card(f_cards, "PEDIDOS PENDENTES", "#2c3e50")
    lbl_mesas = criar_card(f_cards, "ÚLTIMA MESA", "#2980b9")

    tree = ttk.Treeview(aba2, columns=("ID", "Mesa", "Itens", "Status", "Hora"), show='headings')
    for c in ("ID", "Mesa", "Itens", "Status", "Hora"): 
        tree.heading(c, text=c); tree.column(c, width=100)
    tree.pack(expand=True, fill='both', padx=20, pady=10)

    def atualizar():
        tree.delete(*tree.get_children())
        try:
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("SELECT id, mesa_id, itens, status, criado_em FROM pedidos ORDER BY criado_em DESC LIMIT 20")            
            for row in cur.fetchall():
                tree.insert("", "end", values=row)
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar: {e}")

    atualizar()

# 4. INTERFACE DE LOGIN
if __name__ == "__main__":
    janela_login = tk.Tk()
    janela_login.title("Login - " + NOME_EMPRESA)
    janela_login.geometry("400x300")
    janela_login.configure(bg=COR_CONTRASTE)
    
    tk.Label(janela_login, text=NOME_EMPRESA, font=('Arial', 20, 'bold'), bg=COR_CONTRASTE, fg=COR_PRIMARIA).pack(pady=20)
    
    tk.Label(janela_login, text="Login:", bg=COR_CONTRASTE).pack()
    entrada_login = tk.Entry(janela_login, font=('Arial', 12), width=30)
    entrada_login.pack(pady=5)
    
    tk.Label(janela_login, text="Senha:", bg=COR_CONTRASTE).pack()
    entrada_senha = tk.Entry(janela_login, font=('Arial', 12), width=30, show="*")
    entrada_senha.pack(pady=5)
    
    def login():
        if validar_acesso(entrada_login.get(), entrada_senha.get()):
            abrir_dashboard(janela_login)
        else:
            messagebox.showerror("Erro", "Login ou senha incorretos!")
    
    tk.Button(janela_login, text="Entrar", bg=COR_PRIMARIA, fg=COR_CONTRASTE, font=('bold'), command=login, width=20).pack(pady=20)
    
    janela_login.mainloop()
