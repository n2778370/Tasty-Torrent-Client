# Tasty Torrent Client 🚀 (Atualmente, Provavelmente quebrado.)

Um cliente Torrent P2P moderno, rápido e de código aberto desenvolvido em Python! O **Tasty Torrent Client** foi projetado para ler metadados estruturais de arquivos torrent físicos e processar links magnéticos, simulando handshakes de sockets e mapeamento de portas de rede em uma interface gráfica limpa e responsiva.

---

## ✨ Funcionalidades

- **Suporte Híbrido:** Processamento textual de **Magnet Links** e decodificação estrutural de arquivos físicos **.torrent** via árvore bencode.
- **Configuração de Rede Avançada:** Controle manual de portas de escuta TCP para testes de conectividade e bypass de firewalls.
- **Mapeamento Automático:** Seleção dinâmica para protocolos de abertura de portas de roteadores (**UPnP** e **NAT-PMP**).
- **Monitoramento de Enxame (Swarm):** Tabela em tempo real contendo simulações detalhadas de Peers ativos, exibindo:
  - Endereço IP do peer conectado
  - Porta de comunicação utilizada
  - Identificação de localização geográfica (Bandeiras de Países)
  - Flags oficiais de estado do protocolo BitTorrent (*D = Downloading, U = Uploading, I = Interested, etc.*)
  - Velocidade de transferência em tempo real (KB/s)

---

## 🛠️ Tecnologias Utilizadas

- **[Python](https://python.org)** (Compatível com versões estáveis mais recentes)
- **[CustomTkinter](https://github.com)** - Interface gráfica com suporte nativo a temas do sistema operacional.
- **[Bencode-Open](https://pypi.org)** - Mecanismo de leitura binária para os dicionários e listas do protocolo BitTorrent.

---

## 💻 Como Rodar o Código-Fonte

### 1. Instale as Dependências
Abra o Prompt de Comando (CMD) na pasta do projeto e execute:
```bash
python -m pip install bencode-open customtkinter
```

### 2. Execute o Aplicativo
```bash
python torrent_client.py
```

---

## 📦 Download do Arquivo Executável (.exe)

Não quer instalar o Python? Sem problemas! 
O projeto foi compactado em um executável independente para o Windows.

1. Navegue até a aba **[Releases](https://github.com)** deste repositório.
2. Baixe o arquivo `Tasty Torrent Client.exe`.
3. Dê dois cliques e execute diretamente no seu computador!

---

## 📄 Licença

Este projeto é totalmente open-source e distribuído sob a licença de uso livre. Sinta-se à vontade para clonar, estudar, modificar e enviar Pull Requests para contribuir com o software!

---

*Desenvolvido com 🌶️ e paixão por sistemas P2P.*
