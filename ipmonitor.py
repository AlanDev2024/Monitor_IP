import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import subprocess
import psutil
from datetime import datetime

ARQUIVO = "ips.json"
ARQ_GRUPOS = "grupos.json"

# =============================
# TOOLTIP
# =============================
class Tooltip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + 10

        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.geometry(f"+{x}+{y}")

        tk.Label(self.tip, text=self.text,
                 bg="#222", fg="white").pack()

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

# =============================
# DADOS
# =============================
def carregar_ips():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return []

def salvar_ips(lista):
    with open(ARQUIVO, "w") as f:
        json.dump(lista, f, indent=4)

def carregar_grupos():
    if os.path.exists(ARQ_GRUPOS):
        with open(ARQ_GRUPOS, "r") as f:
            return json.load(f)
    return ["GRUPO 1", "GRUPO 2"]

def salvar_grupos(lista):
    with open(ARQ_GRUPOS, "w") as f:
        json.dump(lista, f, indent=4)

# =============================
# PING
# =============================
def verificar_ip(ip):
    try:
        r = subprocess.run(
            ["ping", "-n", "1", "-w", "800", ip],
            stdout=subprocess.DEVNULL
        )
        return r.returncode == 0
    except:
        return False

# =============================
# RELÓGIO
# =============================
def iniciar_relogio():
    def atualizar():
        label_relogio.config(
            text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
        )
        root.after(1000, atualizar)

    atualizar()

# =============================
# DETALHES
# =============================
def abrir_detalhes(pc):
    j = tk.Toplevel(root)
    j.title(pc['nome'])
    j.geometry("280x180")

    status = verificar_ip(pc["ip"])

    tk.Label(j, text=pc["nome"], font=("Arial", 12, "bold")).pack(pady=5)

    tk.Label(j,
        text="ONLINE" if status else "OFFLINE",
        fg="green" if status else "red").pack()

    cpu = tk.Label(j, text="CPU: --")
    cpu.pack()

    ram = tk.Label(j, text="RAM: --")
    ram.pack()

    def loop():
        if status:
            cpu.config(text=f"CPU: {psutil.cpu_percent():.0f}%")
            ram.config(text=f"RAM: {psutil.virtual_memory().percent:.0f}%")
        else:
            cpu.config(text="CPU: --")
            ram.config(text="RAM: --")

        j.after(1000, loop)

    loop()

# =============================
# EDITAR / EXCLUIR
# =============================
def editar_pc(pc):
    j = tk.Toplevel(root)
    j.title("Editar")

    e1 = tk.Entry(j)
    e1.insert(0, pc["nome"])
    e1.pack()

    e2 = tk.Entry(j)
    e2.insert(0, pc["ip"])
    e2.pack()

    grupos = carregar_grupos()
    combo = ttk.Combobox(j, values=grupos, state="readonly")
    combo.set(pc.get("grupo"))
    combo.pack()

    def salvar():
        pc["nome"] = e1.get()
        pc["ip"] = e2.get()
        pc["grupo"] = combo.get()
        salvar_ips(lista_ips)
        atualizar_tela()
        j.destroy()

    tk.Button(j, text="Salvar", command=salvar).pack()

def excluir_pc(pc):
    if messagebox.askyesno("Confirmação", "Excluir?"):
        lista_ips.remove(pc)
        salvar_ips(lista_ips)
        atualizar_tela()

# =============================
# CADASTRO
# =============================
def abrir_cadastro():
    j = tk.Toplevel(root)
    j.title("Cadastrar PC")
    j.geometry("300x220")

    tk.Label(j, text="Nome").pack()
    e1 = tk.Entry(j)
    e1.pack()

    tk.Label(j, text="IP").pack()
    e2 = tk.Entry(j)
    e2.pack()

    grupos = carregar_grupos()
    combo = ttk.Combobox(j, values=grupos, state="readonly")
    combo.pack()
    combo.set(grupos[0])

    def salvar():
        lista_ips.append({
            "nome": e1.get(),
            "ip": e2.get(),
            "grupo": combo.get(),
            "log": []
        })
        salvar_ips(lista_ips)
        atualizar_tela()
        j.destroy()

    tk.Button(j, text="Salvar", command=salvar).pack()

# =============================
# GRUPOS
# =============================
def gerenciar_grupos():
    j = tk.Toplevel(root)
    j.title("Grupos")
    j.geometry("300x350")

    grupos = carregar_grupos()

    lista = tk.Listbox(j)
    lista.pack(fill="both", expand=True)

    for g in grupos:
        lista.insert("end", g)

    e = tk.Entry(j)
    e.pack()

    def add():
        g = e.get().upper()
        if g and g not in grupos:
            grupos.append(g)
            salvar_grupos(grupos)
            lista.insert("end", g)

    def rem():
        sel = lista.curselection()
        if sel:
            grupos.pop(sel[0])
            salvar_grupos(grupos)
            lista.delete(sel[0])

    tk.Button(j, text="Adicionar", command=add).pack()
    tk.Button(j, text="Remover", command=rem).pack()

# =============================
# LINHA
# =============================
def linha_pc(parent, pc, row):
    status = verificar_ip(pc["ip"])

    bg = "#d4edda" if status else "#f8d7da"
    fg = "#155724" if status else "#721c24"

    parent.grid_columnconfigure(0, weight=1)

    frame = tk.Frame(parent, bg=bg)
    frame.grid(row=row, column=0, sticky="ew")

    texto = f"{pc['nome']} | {pc['ip']} | {pc.get('grupo')} | {'ONLINE' if status else 'OFFLINE'}"

    tk.Label(frame, text=texto, bg=bg, fg=fg, anchor="w")\
        .pack(side="left", fill="x", expand=True, padx=10, pady=5)

    btns = tk.Frame(frame, bg=bg)
    btns.pack(side="right", padx=10)

    tk.Button(btns, text="Detalhes", width=10,
              command=lambda: abrir_detalhes(pc)).pack(side="left", padx=5)

    tk.Button(btns, text="Editar", width=10,
              command=lambda: editar_pc(pc)).pack(side="left", padx=5)

    tk.Button(btns, text="Excluir", width=10,
              bg="#c0392b", fg="white",
              command=lambda: excluir_pc(pc)).pack(side="left", padx=5)

# =============================
# DASHBOARD (GRUPOS FECHADOS)
# =============================
def atualizar_tela():
    for w in frame_lista.winfo_children():
        w.destroy()

    grupos = carregar_grupos()

    for grupo in grupos:
        container = tk.Frame(frame_lista)
        container.pack(fill="x", pady=5)

        header = tk.Frame(container, bg="#ddd")
        header.pack(fill="x")

        label = tk.Label(
            header,
            text=f"📁 {grupo} ▶",
            bg="#ddd",
            font=("Arial", 12, "bold"),
            anchor="w"
        )
        label.pack(side="left", fill="x", expand=True, padx=10)

        tabela = tk.Frame(container)

        pcs = [p for p in lista_ips if p.get("grupo") == grupo]

        for i, pc in enumerate(pcs):
            linha_pc(tabela, pc, i)

        state = {"open": False}

        def make_toggle(frame, lbl, st, nome):
            def toggle(event=None):
                if st["open"]:
                    frame.pack_forget()
                    lbl.config(text=f"📁 {nome} ▶")
                    st["open"] = False
                else:
                    frame.pack(fill="x")
                    lbl.config(text=f"📁 {nome} ▼")
                    st["open"] = True
            return toggle

        toggle = make_toggle(tabela, label, state, grupo)

        header.bind("<Button-1>", toggle)
        label.bind("<Button-1>", toggle)

# =============================
# MAIN
# =============================
root = tk.Tk()

caminho_icone = os.path.join(
    os.path.dirname(__file__),
    "icons",
    "favicon.ico"
)

try:
    root.iconbitmap(caminho_icone)
except Exception as e:
    print("Erro ao carregar ícone:", e)

root.title("Monitor de Rede")
root.state("zoomed")

# =============================
# MENU COMPLETO
# =============================
menu = tk.Menu(root)

m = tk.Menu(menu, tearoff=0)
m.add_command(label="Cadastrar PC", command=abrir_cadastro)
m.add_command(label="Gerenciar Grupos", command=gerenciar_grupos)
m.add_separator()
m.add_command(label="Atualizar", command=atualizar_tela)
m.add_command(label="Sair", command=root.quit)

menu.add_cascade(label="Sistema", menu=m)
root.config(menu=menu)

# =============================
# RELÓGIO
# =============================
topo = tk.Frame(root, bg="#f1f1f1")
topo.pack(fill="x")

label_relogio = tk.Label(
    topo,
    font=("Arial", 12, "bold"),
    bg="#f1f1f1"
)
label_relogio.pack(side="left", padx=10)

iniciar_relogio()

# =============================
# LISTA
# =============================
frame_lista = tk.Frame(root)
frame_lista.pack(fill="both", expand=True)

lista_ips = carregar_ips()

atualizar_tela()

root.mainloop()