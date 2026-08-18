# 🚀 Como Executar o LABRI no Google Colab com Google Drive

Este guia mostra como subir e rodar o **LABRI** no Google Colab de forma 100% automática, garantindo que todos os boletins gerados (HTML e PDF) e os dados de curadoria JSON sejam salvos **diretamente no seu Google Drive**.

---

## 📁 Passo 1: Subir a pasta `LABRI` para o Google Drive

1. Abra o [Google Drive](https://drive.google.com).
2. Arraste a pasta inteira **`LABRI`** para a raiz do seu Drive (**Meu Drive** / **My Drive**).
   - O caminho ficará: `Meu Drive/LABRI/` (ou `Meu Drive/LABRI/LABRI/`).
   - Todos os arquivos do projeto (`labri.py`, `config.yaml`, `agent/`, `collectors/`, `generators/`, `colab/`, etc.) devem estar dentro dela.

---

## 📓 Passo 2: Abrir o Notebook no Google Colab

1. No Google Drive, navegue até a pasta `LABRI/colab/`.
2. Dê um duplo clique no arquivo **`LABRI_Google_Colab.ipynb`** (ou clique com o botão direito -> *Abrir com* -> *Google Colaboratory*).
3. Se preferir, abra [colab.research.google.com](https://colab.research.google.com), clique na aba **Upload** e selecione o arquivo `LABRI_Google_Colab.ipynb`.

---

## ⚡ Passo 3: Executar o Notebook

Execute as células em ordem (ou clique no menu **Ambiente de execução** -> **Executar tudo**):

1. **Passo 1 (Conectar Google Drive)**:
   - Clique em permitir o acesso ao seu Google Drive quando solicitado.
   - O script localiza a pasta `LABRI` no seu Drive e define como diretório de trabalho ativo.
2. **Passo 2 (Instalar Dependências)**:
   - Instala automaticamente os pacotes do `requirements.txt` e o Chromium para converter o PDF.
3. **Passo 3 (Executar o LABRI)**:
   - Coleta as notícias das últimas 24h (DW, The Conversation, BBC).
   - Realiza a curadoria com o Gemini:
     - **Resumo Factual (5 linhas)**
     - **Justificativa de Relevância Diária (5 linhas)**
     - **Critérios Multidisciplinares de 1 a 10**
   - Renderiza o Boletim em HTML e PDF vetorial.
4. **Passo 4 (Visualizar/Baixar)**:
   - Mostra os caminhos dos arquivos salvos e permite baixar o PDF imediatamente.

---

## 💾 Onde os arquivos ficam salvos no Google Drive?

Como o notebook altera o diretório de trabalho diretamente para a pasta do Drive, **nenhum arquivo é perdido quando a sessão do Colab é encerrada**:

- 🌐 **Boletins Interativos (HTML)**: `Meu Drive/LABRI/output/boletins/boletim_YYYY-MM-DD_HHhMM.html`
- 📄 **Boletins para Impressão (PDF)**: `Meu Drive/LABRI/output/boletins/boletim_YYYY-MM-DD_HHhMM.pdf`
- 📋 **Fichas e Rankings Curados (JSON)**: `Meu Drive/LABRI/data/curated/curated_YYYY-MM-DD_HHhMM.json`
