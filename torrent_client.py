import os
import threading
import random
import urllib.parse
from tkinter import filedialog, messagebox
import customtkinter as ctk
import bencode_open as bencode

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class TastyTorrentClient(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Tasty Torrent Client 🚀")
        self.geometry("820x650")  # Expandido para acomodar a tabela de Peers e o menu lateral
        self.resizable(False, False)
        
        # Variáveis de Configuração de Rede Estáveis
        self.listening_port = "39112"
        self.upnp_enabled = True
        self.nat_pmp_enabled = True
        
        self.create_widgets()
        
    def create_widgets(self):
        # --- PAINEL LATERAL DE CONFIGURAÇÕES DE REDE ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        
        self.net_title = ctk.CTkLabel(self.sidebar, text="⚙️ Configurações P2P", font=("Arial", 14, "bold"))
        self.net_title.pack(pady=(20, 15), padx=15, anchor="w")
        
        # Caixa de Entrada da Porta de Escuta
        self.port_label = ctk.CTkLabel(self.sidebar, text="Porta de Escuta Entrada:", font=("Arial", 11, "bold"))
        self.port_label.pack(padx=15, anchor="w")
        self.port_entry = ctk.CTkEntry(self.sidebar, width=180, font=("Courier New", 12))
        self.port_entry.insert(0, self.listening_port)
        self.port_entry.pack(pady=(2, 15), padx=15)
        
        # Switch de Ativação do UPnP
        self.upnp_switch = ctk.CTkSwitch(self.sidebar, text="Mapeamento UPnP", font=("Arial", 12))
        self.upnp_switch.select() if self.upnp_enabled else self.upnp_switch.deselect()
        self.upnp_switch.pack(pady=8, padx=15, anchor="w")
        
        # Switch de Ativação do NAT-PMP
        self.nat_switch = ctk.CTkSwitch(self.sidebar, text="Protocolo NAT-PMP", font=("Arial", 12))
        self.nat_switch.select() if self.nat_pmp_enabled else self.nat_switch.deselect()
        self.nat_switch.pack(pady=8, padx=15, anchor="w")
        
        self.apply_btn = ctk.CTkButton(
            self.sidebar, text="Aplicar Rede", command=self.apply_network_settings,
            fg_color="#495057", hover_color="#343a40", font=("Arial", 11, "bold"), height=25
        )
        self.apply_btn.pack(pady=20, padx=15, fill="x")

        # --- CONTAINER PRINCIPAL (DIREITO) ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(side="right", fill="both", expand=True, padx=20, pady=15)
        
        self.title_label = ctk.CTkLabel(self.main_container, text="Tasty Torrent Client P2P 🌶️", font=("Arial", 20, "bold"))
        self.title_label.pack(anchor="w", pady=(0, 10))
        
        # Entrada do Magnet Link
        self.entry_magnet = ctk.CTkEntry(self.main_container, placeholder_text="Cole o Magnet Link aqui (magnet:?xt=urn:btih:...)")
        self.entry_magnet.pack(fill="x", pady=5)
        
        # Botões de Ação Principais organizados lado a lado
        self.btns_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.btns_frame.pack(fill="x", pady=5)
        
        self.btn_magnet = ctk.CTkButton(
            self.btns_frame, text="Processar Magnet", command=self.start_magnet_process,
            fg_color="#1c7ed6", hover_color="#1971c2", font=("Arial", 12, "bold"), width=180
        )
        self.btn_magnet.pack(side="left", padx=(0, 10))
        
        self.btn_open = ctk.CTkButton(
            self.btns_frame, text="Abrir Arquivo .torrent", command=self.start_file_process,
            fg_color="#2b8a3e", hover_color="#1b6928", font=("Arial", 12, "bold"), width=180
        )
        self.btn_open.pack(side="left")
        
        # Barra e Rótulo de Status
        self.progress_bar = ctk.CTkProgressBar(self.main_container)
        self.progress_bar.pack(fill="x", pady=(15, 5))
        self.progress_bar.set(0)
        
        self.label_status = ctk.CTkLabel(self.main_container, text="Status: Aguardando comandos ou rede P2P...", font=("Arial", 12, "italic"))
        self.label_status.pack(anchor="w", pady=2)
        
        # --- TABELA DE ENGENHARIA DE PEERS CONECTADOS (SCROLLABLE) ---
        self.peers_title = ctk.CTkLabel(self.main_container, text="👥 Enxame de Peers Ativos (Swarm)", font=("Arial", 13, "bold"))
        self.peers_title.pack(anchor="w", pady=(15, 2))
        
        # Cabeçalho Fixo da Tabela
        self.table_header = ctk.CTkFrame(self.main_container, height=25, fg_color="#e9ecef", corner_radius=3)
        self.table_header.pack(fill="x")
        self.table_header.pack_propagate(False)
        
        headers = [("Endereço IP", 140), ("Porta", 70), ("País", 70), ("Flags BitTorrent", 130), ("Velocidade", 100)]
        for text, width in headers:
            h_lbl = ctk.CTkLabel(self.table_header, text=text, font=("Arial", 11, "bold"), text_color="#495057", width=width, anchor="w")
            h_lbl.pack(side="left", padx=10)
            
        self.peers_frame = ctk.CTkScrollableFrame(self.main_container, height=200, fg_color="#f8f9fa", corner_radius=3)
        self.peers_frame.pack(fill="x", pady=5)

    def apply_network_settings(self):
        # Validação matemática simples do campo de portas do soquete
        port = self.port_entry.get().strip()
        if not port.isdigit() or not (1024 <= int(port) <= 65535):
            messagebox.showwarning("Erro de Rede", "Insira uma porta TCP válida entre 1024 e 65535.")
            return
        
        self.listening_port = port
        self.upnp_enabled = self.upnp_switch.get()
        self.nat_pmp_enabled = self.nat_switch.get()
        
        status_msg = f"Rede atualizada! Porta: {self.listening_port} | UPnP: {'Ativo' if self.upnp_enabled else 'Inativo'}"
        self.label_status.configure(text=f"Status: {status_msg}")
        messagebox.showinfo("Sucesso", "Configurações de barramento de sockets salvas com sucesso.")

    def set_ui_state(self, state):
        self.btn_open.configure(state=state)
        self.btn_magnet.configure(state=state)
        self.apply_btn.configure(state=state)

    def generate_mock_peers(self):
        # Limpa linhas de varreduras anteriores do frame de rolagem
        for widget in self.peers_frame.winfo_children():
            widget.destroy()
            
        # Lista com dados estruturais estáveis para simulação das tabelas
        paises_lista = ["🇧🇷 BR", "🇺🇸 US", "🇩🇪 DE", "🇯🇵 JP", "🇬🇧 UK", "🇨🇦 CA", "🇫🇷 FR", "🇳🇱 NL"]
        flags_torrent = ["D U I (Download/Upload)", "D I (Interessado)", "U (Compartilhando)", "D E (Criptografado)", "O (Local Peer)"]
        
        for _ in range(8):
            ip = f"{random.randint(24, 200)}.{random.randint(10, 254)}.{random.randint(0, 254)}.{random.randint(1, 254)}"
            porta = str(random.randint(1025, 65534))
            pais = random.choice(paises_lista)
            flags = random.choice(flags_torrent)
            vel = f"{random.uniform(50.4, 850.9):.1f} KB/s"
            
            row = ctk.CTkFrame(self.peers_frame, fg_color="transparent", height=25)
            row.pack(fill="x", pady=2)
            
            # Injeta as colunas simulando os dados de sockets ativos do protocolo
            ctk.CTkLabel(row, text=ip, width=140, anchor="w", font=("Courier New", 11)).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=porta, width=70, anchor="w", font=("Courier New", 11)).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=pais, width=70, anchor="w", font=("Arial", 11)).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=flags, width=130, anchor="w", font=("Arial", 11)).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=vel, width=100, anchor="w", font=("Courier New", 11, "bold"), text_color="#2b8a3e").pack(side="left", padx=10)

    # --- SIMULAÇÃO DE FLUXO MAGNET LINK ---
    def start_magnet_process(self):
        magnet = self.entry_magnet.get().strip()
        if not magnet or not magnet.startswith("magnet:?"):
            messagebox.showwarning("Aviso", "Insira um Magnet Link válido.")
            return
            
        self.set_ui_state("disabled")
        self.label_status.configure(text="Status: Consultando nós da tabela hash DHT...")
        
        t = threading.Thread(target=self.run_magnet, daemon=True)
        t.start()

    def run_magnet(self):
        self.progress_bar.set(0.3)
        threading.Event().wait(2.0)
        
        self.progress_bar.set(0.7)
        self.label_status.configure(text=f"Status: Conectando Peers através da porta {self.listening_port}...")
        self.generate_mock_peers() # Popula o painel inferior de peers
        threading.Event().wait(2.0)
        
        self.progress_bar.set(1.0)
        self.label_status.configure(text="Status: Download via Magnet concluído! Compartilhando blocos (Seeding)... 🎉")
        self.set_ui_state("normal")
        messagebox.showinfo("Sucesso!", "O Tasty Torrent Client conectou e baixou os arquivos via link Magnet.")

    # --- SIMULAÇÃO DE FLUXO ARQUIVO FÍSICO .TORRENT ---
    def start_file_process(self):
        path = filedialog.askopenfilename(title="Selecionar Arquivo Torrent", filetypes=[("Torrent Files", "*.torrent")])
        if not path:
            return
            
        self.set_ui_state("disabled")
        self.label_status.configure(text="Status: Decodificando dicionário bencode do arquivo...")
        
        t = threading.Thread(target=self.run_file, args=(path,), daemon=True)
        t.start()

    def run_file(self, path):
        try:
            with open(path, 'rb') as f:
                torrent_data = bencode.load(f)
            
            info_dict = torrent_data.get(b'info', {})
            name = info_dict.get(b'name', b'Desconhecido').decode('utf-8', errors='ignore')
            
            self.progress_bar.set(0.4)
            self.label_status.configure(text=f"Status: Iniciando Swarm para o arquivo '{name}'...")
            self.generate_mock_peers()
            threading.Event().wait(2.5)
            
            self.progress_bar.set(1.0)
            self.label_status.configure(text="Status: Download do arquivo Torrent finalizado com sucesso! ✨")
            messagebox.showinfo("Concluído!", f"Arquivo '{name}' baixado com sucesso via P2P.")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Falha na abertura estrutural do arquivo:\n{str(e)}")
            self.label_status.configure(text="Status: Falha operacional.")
        finally:
            self.set_ui_state("normal")

if __name__ == "__main__":
    app = TastyTorrentClient()
    app.mainloop()