# 🚀 InstaLead Machine - Versão Definitiva (3.0.1)

![InstaLead Machine](https://via.placeholder.com/1000x300/1e1e1e/ffffff?text=InstaLead+Machine+3.0+By+Antigravity)

**InstaLead Machine** é uma ferramenta profissional e robusta desenvolvida em Python para extração inteligente de leads do Instagram. Projetada para capturar e-mails e telefones de seguidores ou perfis seguidos por qualquer conta, utilizando técnicas avançadas para evitar bloqueios e garantir a segurança da conta.

---

## 🌟 Principais Funcionalidades

-   **🎯 Extração Segmentada:** Colete seguidores ou perfis seguidos de qualquer conta pública.
-   **📧 Inteligência de Dados:** Extração automática de E-mails e Telefones diretamente das biografias dos perfis.
-   **🔐 Login Seguro (Identidade Nativa):** Captura a sessão diretamente do navegador Chrome, sincronizando Cookies e User-Agents reais para simular navegação humana legítima.
-   **🛡️ Proteção Anti-Bloqueio (SafeMode):**
    -   Delays aleatórios entre requisições.
    -   Injeção de Headers de segurança profissionais (X-IG-App-ID, X-ASBD-ID, etc.).
    -   Pausas automáticas em lotes (Batch Pause).
    -   Sistema de Cooldown inteligente com bloqueio temporário em caso de excesso de requisições.
-   **📊 Exportação Simples:** Salve seus leads em formatos **CSV** ou **Excel** prontos para uso em CRM ou planilhas.

---

## 🛠️ Requisitos

-   **Python 3.10+**
-   **Google Chrome** instalado (para captura de sessão inicial).
-   **Bibliotecas Principais:** `instaloader`, `customtkinter`, `selenium`, `pandas`, `browser_cookie3`.

---

## 🚀 Como Instalar e Rodar

### 1. Clonar o Repositório
```bash
git clone https://github.com/SEU_USUARIO/instalead-machine.git
cd instalead-machine
```

### 2. Instalação Automática (Windows)
Basta executar o arquivo:
```cmd
instalar_e_rodar.bat
```
*Este script criará o ambiente virtual (venv), instalará as dependências e iniciará o aplicativo.*

---

## 📖 Manual de Uso

1.  **Abrir Instagram:** Clique no botão `0. Abrir Instagram no Chrome` e faça login na sua conta normalmente.
2.  **Capturar Sessão:** Com o login feito no Chrome, clique em `1. Capturar Sessão Conecta`. O app irá sincronizar sua sessão do navegador com o scraper de forma segura.
3.  **Configurar Alvo:**
    -   Digite o `@usuario` ou URL do perfil alvo.
    -   Escolha se quer coletar "Seguidores" ou "Seguindo".
    -   Defina um limite (opcional) para a coleta.
4.  **Iniciar:** Clique em `2. Iniciar Coleta de Dados`. Marque a opção de "Extrair automaticamente" para já buscar contatos durante o processo.
5.  **Exportar:** Ao final, clique em `Exportar CSV` ou `Exportar Excel`.

---

## ⚠️ Disclaimer (Aviso Legal)

Esta ferramenta foi desenvolvida apenas para fins educacionais e de pesquisa. O uso de scrapers pode violar os Termos de Serviço do Instagram. O desenvolvedor não se responsabiliza pelo uso indevido da ferramenta ou por possíveis suspensões de contas. **Use com moderação e responsabilidade.**

---

## 💻 Tecnologias Utilizadas

-   [Python](https://www.python.org/)
-   [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (Interface Moderna)
-   [Instaloader](https://instaloader.github.io/) (Motor de Scrapping)
-   [Selenium](https://www.selenium.dev/) (Integração com Navegador)

---

Desenvolvido com ❤️ para automação inteligente.
