# Como publicar o LABRI no Streamlit Community Cloud (Share Streamlit)

Siga este passo a passo simples para colocar o sistema no ar para o seu professor testar.

---

### 📌 1. Estrutura dos Arquivos para o GitHub

Certifique-se de que o seu repositório no GitHub contenha os seguintes arquivos e pastas:
```text
LABRI/
├── streamlit_app.py          <-- Arquivo principal da interface web
├── requirements.txt          <-- Dependências (inclui streamlit, feedparser, etc.)
├── config.yaml               <-- Configurações padrão
├── agent/
│   ├── __init__.py
│   └── curator.py
├── collectors/
│   ├── __init__.py
│   ├── article_reader.py
│   └── rss_collector.py
├── generators/
│   ├── __init__.py
│   ├── bulletin_builder.py
│   ├── html_renderer.py
│   └── templates/
│       └── boletim.html
└── colab/ (opcional)
```

---

### 📌 2. Configurar o Deploy no Streamlit Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io) e faça login com sua conta do **GitHub**.
2. Clique no botão **"New app"** (ou "Create app").
3. Preencha os campos:
   - **Repository:** selecione seu repositório (ex: `seu-usuario/labri`)
   - **Branch:** `main` (ou `master`)
   - **Main file path:** `streamlit_app.py` *(ATENÇÃO: use `streamlit_app.py`, não `labri.py`)*
4. Antes de clicar em Deploy, clique em **"Advanced settings..."** (ou configure depois em *App Settings* -> *Secrets*):
   - Na seção **Secrets**, adicione a chave da API do Gemini assim:
     ```toml
     GEMINI_API_KEY = "SUA_CHAVE_AQUI"
     ```
5. Clique em **"Deploy!"**.

---

### 📌 3. Como o Professor vai usar?
- Você receberá um link público (ex: `https://labri-noticias.streamlit.app`).
- O professor pode abrir esse link no computador ou celular.
- Na barra lateral, ele clica em **"🚀 Gerar Boletim Diário"**.
- O sistema coleta as notícias das últimas 24h, o Gemini analisa e classifica com notas de 1 a 10, e exibe o painel interativo completo com busca, filtros por editoria e opção de baixar o HTML/PDF.
