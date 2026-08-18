#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║  LABRI — Versão Streamlit Cloud                          ║
║  Monitoramento e Curadoria Multidisciplinar de Notícias  ║
║  Interface Web Interativa                                ║
╚══════════════════════════════════════════════════════════╝
"""

import streamlit as st
import yaml
import json
import time
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ── Configuração da Página ──
st.set_page_config(
    page_title="LABRI — Curadoria de Notícias",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS Customizado ──
st.markdown("""
<style>
    /* Remove padding extra do Streamlit */
    .block-container { padding-top: 2rem; }
    
    /* Header customizado */
    .labri-header {
        background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
        color: white;
        padding: 2rem 2.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }
    .labri-header h1 {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: 3px;
        margin: 0;
        color: white !important;
    }
    .labri-header p {
        font-size: 0.9rem;
        opacity: 0.85;
        margin: 0.3rem 0 0 0;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    
    /* Stat cards */
    .stat-row {
        display: flex;
        gap: 1rem;
        margin: 1rem 0 1.5rem;
    }
    .stat-card {
        flex: 1;
        background: linear-gradient(135deg, #f0f9ff, #e0f2fe);
        border: 1px solid #bae6fd;
        border-radius: 10px;
        padding: 1.2rem 1.4rem;
        text-align: center;
    }
    .stat-card .stat-value {
        font-size: 2rem;
        font-weight: 800;
        color: #0369a1;
        line-height: 1;
    }
    .stat-card .stat-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #64748b;
        font-weight: 600;
        margin-top: 0.3rem;
    }
    
    /* News card */
    .news-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        transition: box-shadow 0.2s;
    }
    .news-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }
    .news-card.highlight {
        border-left: 4px solid #2563eb;
    }
    
    /* Score badge */
    .score-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 42px;
        height: 42px;
        border-radius: 50%;
        font-size: 1.1rem;
        font-weight: 800;
        color: white;
    }
    .score-high { background: linear-gradient(135deg, #059669, #10b981); }
    .score-good { background: linear-gradient(135deg, #2563eb, #3b82f6); }
    .score-mid  { background: linear-gradient(135deg, #d97706, #f59e0b); }
    .score-low  { background: linear-gradient(135deg, #6b7280, #9ca3af); }
    
    /* Source badges */
    .source-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 700;
        color: white;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .badge-dw { background: #0057b7; }
    .badge-theconversation { background: #059669; }
    .badge-bbc { background: #dc2626; }
    .badge-outro { background: #64748b; }
    
    /* Info blocks */
    .info-block {
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
    }
    .info-block-summary {
        background: #f0f9ff;
        border: 1px solid #bae6fd;
        border-left: 4px solid #0284c7;
    }
    .info-block-relevance {
        background: #fff7ed;
        border: 1px solid #fed7aa;
        border-left: 4px solid #ea580c;
    }
    .info-block h4 {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 0.5rem;
    }
    .info-block-summary h4 { color: #0369a1; }
    .info-block-relevance h4 { color: #c2410c; }
    .info-block p {
        font-size: 0.88rem;
        line-height: 1.7;
        color: #334155;
        text-align: justify;
        margin: 0;
    }
    
    /* Criteria table */
    .criteria-table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        font-size: 0.85rem;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #e2e8f0;
        margin-top: 0.5rem;
    }
    .criteria-table th, .criteria-table td {
        padding: 0.6rem 0.9rem;
        text-align: left;
        border-bottom: 1px solid #e2e8f0;
    }
    .criteria-table th {
        background: #f1f5f9;
        font-weight: 700;
        font-size: 0.75rem;
        text-transform: uppercase;
    }
    .criteria-table .col-name {
        width: 28%;
        font-weight: 600;
        color: #0f172a;
    }
    .criteria-table .col-value {
        color: #475569;
        line-height: 1.6;
    }
    .criteria-table tr:last-child td { border-bottom: none; }
    
    /* Sidebar tweaks */
    [data-testid="stSidebar"] {
        background: #1e293b !important;
    }
    [data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    [data-testid="stSidebar"] .stMarkdown p {
        color: #94a3b8 !important;
    }
    
    /* Editorial note */
    .editorial-note {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        margin-top: 2rem;
        font-size: 0.85rem;
        color: #475569;
        line-height: 1.7;
    }
    .editorial-note h4 {
        font-size: 0.9rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    
    /* Keyword tag */
    .keyword-tag {
        display: inline-block;
        background: #dbeafe;
        color: #1d4ed8;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 0 4px 4px 0;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# FUNÇÕES AUXILIARES
# ═══════════════════════════════════════════════════════════

def obter_api_key():
    """Obtém API key dos Streamlit Secrets ou da sidebar."""
    # Tenta pegar dos secrets do Streamlit Cloud
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    # Tenta do config.yaml local
    try:
        config_path = Path("config.yaml")
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            key = config.get("gemini", {}).get("api_key", "")
            if key and key != "COLE_SUA_CHAVE_AQUI":
                return key
    except Exception:
        pass
    return None


def montar_config(api_key: str) -> dict:
    """Monta o dicionário de configuração para o LABRI."""
    try:
        config_path = Path("config.yaml")
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
            config["gemini"]["api_key"] = api_key
            return config
    except Exception:
        pass

    # Config padrão caso não encontre o config.yaml
    return {
        "gemini": {
            "api_key": api_key,
            "modelo": "gemini-2.0-flash",
        },
        "fontes": [
            {
                "id": "dw",
                "nome": "DW Brasil",
                "web_url": "https://www.dw.com/pt-br/not%C3%ADcias/s-7111",
                "rss_urls": ["https://rss.dw.com/xml/rss-br-all"],
            },
            {
                "id": "theconversation",
                "nome": "The Conversation Brasil",
                "web_url": "https://theconversation.com/br",
                "rss_urls": [
                    "https://theconversation.com/br/articles.atom",
                    "https://theconversation.com/br/articles",
                ],
            },
            {
                "id": "bbc",
                "nome": "BBC News Brasil",
                "rss_urls": ["https://feeds.bbci.co.uk/portuguese/rss.xml"],
            },
        ],
        "coleta": {
            "janela_horas": 24,
            "max_noticias_por_fonte": 30,
            "timeout_segundos": 25,
        },
        "saida": {"pasta": "output/boletins"},
    }


def get_score_class(nota):
    if nota >= 9:
        return "score-high"
    elif nota >= 7:
        return "score-good"
    elif nota >= 5:
        return "score-mid"
    return "score-low"


def get_badge_class(fonte_id):
    mapping = {
        "dw": "badge-dw",
        "theconversation": "badge-theconversation",
        "bbc": "badge-bbc",
    }
    return mapping.get(fonte_id, "badge-outro")


def get_badge_label(fonte_id, fonte_nome):
    mapping = {
        "dw": "DW Brasil",
        "theconversation": "The Conversation",
        "bbc": "BBC News Brasil",
    }
    return mapping.get(fonte_id, fonte_nome)


def render_noticia_card(n, is_destaque=False):
    """Renderiza um card de notícia com HTML customizado."""
    nota = n.get("nota_relevancia", 5)
    score_cls = get_score_class(nota)
    badge_cls = get_badge_class(n.get("fonte_id", ""))
    badge_label = get_badge_label(n.get("fonte_id", ""), n.get("fonte_nome", ""))
    highlight_cls = "highlight" if is_destaque else ""

    card_html = f"""
    <div class="news-card {highlight_cls}">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.6rem; flex-wrap: wrap; gap: 8px;">
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span class="source-badge {badge_cls}">{badge_label}</span>
                <span class="keyword-tag">{n.get('tema_principal', 'Geral')}</span>
                <span style="font-size: 0.75rem; color: #94a3b8;">{n.get('data', '')} · {n.get('horario', '')}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px;">
                <span class="score-badge {score_cls}">{nota}</span>
                <span style="font-size: 0.78rem; color: #64748b; line-height: 1.3;">
                    <strong style="color: #0f172a;">#{n.get('ranking_posicao', '-')}/{n.get('ranking_total', '-')}</strong><br>
                    {n.get('classificacao_nota', '')}
                </span>
            </div>
        </div>
        <h3 style="font-size: 1.1rem; font-weight: 700; color: #0f172a; line-height: 1.4; margin: 0.3rem 0;">
            {n.get('titulo', 'Sem título')}
        </h3>
        <div style="font-size: 0.85rem; color: #475569; margin: 0.4rem 0; display: flex; align-items: flex-start; gap: 6px;">
            <span>📌</span> <span>{n.get('acontecimento_central', n.get('titulo', ''))}</span>
        </div>
        <a href="{n.get('url', '#')}" target="_blank" style="font-size: 0.8rem; color: #2563eb; text-decoration: none; font-weight: 500;">
            🔗 Ler matéria original →
        </a>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)


def render_analise_completa(n):
    """Renderiza a análise completa (resumo, justificativa, tabela de critérios)."""
    resumo_html = f"""
    <div class="info-block info-block-summary">
        <h4>📋 Resumo Factual (5 Linhas)</h4>
        <p>{n.get('resumo_factual', 'Resumo não disponível.')}</p>
    </div>
    """
    st.markdown(resumo_html, unsafe_allow_html=True)

    relevancia_html = f"""
    <div class="info-block info-block-relevance">
        <h4>⚖️ Justificativa de Relevância Diária — Nota {n.get('nota_relevancia', '?')}/10 · #{n.get('ranking_posicao', '?')}</h4>
        <p>{n.get('justificativa_nota', 'Justificativa não disponível.')}</p>
        <div style="display: flex; gap: 16px; margin-top: 8px; padding-top: 8px; border-top: 1px solid rgba(0,0,0,0.06); font-size: 0.8rem; color: #64748b;">
            <span>Recomendação: <strong style="color: #0f172a;">{n.get('recomendacao', '-')}</strong></span>
            <span>Classificação: <strong style="color: #0f172a;">{n.get('classificacao_nota', '-')}</strong></span>
        </div>
    </div>
    """
    st.markdown(relevancia_html, unsafe_allow_html=True)

    tabela_html = f"""
    <table class="criteria-table">
        <thead>
            <tr><th>Critério</th><th>Avaliação</th></tr>
        </thead>
        <tbody>
            <tr>
                <td class="col-name">A. Impacto & Consequências</td>
                <td class="col-value"><strong>Dimensões:</strong> {n.get('impactos_dimensoes', '-')}<br>{n.get('impacto_avaliacao', '-')}</td>
            </tr>
            <tr>
                <td class="col-name">B. Abrangência do Alcance</td>
                <td class="col-value">{n.get('abrangencia_avaliacao', '-')}</td>
            </tr>
            <tr>
                <td class="col-name">C. Transbordamento</td>
                <td class="col-value"><strong>Grau {n.get('transbordamento_grau', '-')}:</strong> <em>{n.get('transbordamento_areas', '-')}</em><br>{n.get('transbordamento_just', '-')}</td>
            </tr>
            <tr>
                <td class="col-name">D. Valor Contextual</td>
                <td class="col-value">{n.get('valor_contextual_avaliacao', '-')}</td>
            </tr>
        </tbody>
    </table>
    """
    st.markdown(tabela_html, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# PIPELINE DE EXECUÇÃO
# ═══════════════════════════════════════════════════════════

def executar_pipeline(config: dict) -> list[dict]:
    """Executa o pipeline completo do LABRI e retorna as fichas ranqueadas."""
    from collectors.rss_collector import RSSCollector
    from collectors.article_reader import ArticleReader
    from agent.curator import Curator

    # ── Etapa 1: Coleta ──
    with st.status("📡 **Etapa 1/3 — Coletando notícias das últimas 24h...**", expanded=True) as status:
        collector = RSSCollector(config)
        noticias_brutas = collector.coletar()

        if not noticias_brutas:
            st.error("⚠️ Nenhuma notícia encontrada nas últimas 24h. Verifique sua conexão.")
            return []

        total = len(noticias_brutas)
        por_fonte = defaultdict(int)
        for n in noticias_brutas:
            por_fonte[n["fonte_nome"]] += 1

        for fonte, qtd in por_fonte.items():
            st.write(f"   ✅ **{fonte}**: {qtd} matéria(s)")
        st.write(f"   📊 **Total: {total} matérias coletadas**")
        status.update(label=f"✅ Etapa 1/3 — {total} notícias coletadas", state="complete")

    # ── Etapa 2: Curadoria com Gemini ──
    with st.status(f"🤖 **Etapa 2/3 — Agente analisando {total} matérias com Gemini...**", expanded=True) as status:
        reader = ArticleReader()
        curator = Curator(config)
        fichas_individuais = []
        progress_bar = st.progress(0, text="Iniciando análise individual...")

        for i, noticia in enumerate(noticias_brutas, 1):
            titulo_curto = noticia["titulo"][:60]
            progress_bar.progress(
                i / total,
                text=f"[{i:02d}/{total:02d}] {titulo_curto}{'...' if len(noticia['titulo']) > 60 else ''}"
            )
            conteudo = reader.ler(noticia["url"])
            ficha = curator.analisar_materia(noticia, conteudo)
            fichas_individuais.append(ficha)

        progress_bar.progress(1.0, text="✅ Análise individual concluída!")
        st.write("🏆 Comparando e estabelecendo Ranking Diário (1 a 10)...")
        fichas_ranqueadas = curator.ranquear_e_pontuar_conjunto(fichas_individuais)
        status.update(label=f"✅ Etapa 2/3 — {total} matérias analisadas e ranqueadas", state="complete")

    # ── Etapa 3: Gera HTML para download ──
    with st.status("📄 **Etapa 3/3 — Gerando Boletim HTML...**", expanded=True) as status:
        from generators.bulletin_builder import BulletinBuilder
        from generators.html_renderer import HTMLRenderer

        builder = BulletinBuilder()
        boletim = builder.construir(fichas_ranqueadas)
        renderer = HTMLRenderer()

        agora = datetime.now()
        contexto = {
            **boletim,
            "data_geracao": agora.strftime("%d/%m/%Y"),
            "hora_geracao": agora.strftime("%H:%M"),
            "dia_semana": renderer._dia_semana(agora),
        }
        template = renderer.env.get_template("boletim.html")
        html_content = template.render(**contexto)

        # Salva em session state
        st.session_state["html_boletim"] = html_content
        st.session_state["boletim_nome"] = f"boletim_{agora.strftime('%Y-%m-%d_%Hh%M')}.html"
        status.update(label="✅ Etapa 3/3 — Boletim HTML gerado com sucesso!", state="complete")

    return fichas_ranqueadas


# ═══════════════════════════════════════════════════════════
# INTERFACE PRINCIPAL
# ═══════════════════════════════════════════════════════════

# ── Sidebar ──
with st.sidebar:
    st.markdown("## 📰 LABRI")
    st.markdown(
        "<p style='font-size: 0.75rem; letter-spacing: 1px; text-transform: uppercase; opacity: 0.7;'>"
        "Curadoria & Relevância Multidisciplinar</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # API Key
    api_key = obter_api_key()
    if not api_key:
        st.warning("⚠️ Chave de API do Gemini não encontrada nos Secrets.")
        api_key_input = st.text_input(
            "🔑 Cole sua API Key do Gemini:",
            type="password",
            help="Obtenha em https://aistudio.google.com/apikey",
        )
        if api_key_input:
            api_key = api_key_input
    else:
        st.success("🔑 API Key configurada via Secrets")

    st.divider()

    # Botão de gerar
    gerar_btn = st.button(
        "🚀 Gerar Boletim Diário",
        use_container_width=True,
        type="primary",
        disabled=not api_key,
    )

    st.divider()

    # Download do HTML
    if "html_boletim" in st.session_state:
        st.download_button(
            label="📥 Baixar Boletim HTML",
            data=st.session_state["html_boletim"],
            file_name=st.session_state.get("boletim_nome", "boletim.html"),
            mime="text/html",
            use_container_width=True,
        )

    st.divider()
    st.markdown(
        "<p style='font-size: 0.7rem; opacity: 0.5; text-align: center;'>"
        "LABRI · Sistema de Relevância Diária<br>"
        "Escala 1 a 10 · Ciclo de 24 Horas</p>",
        unsafe_allow_html=True,
    )


# ── Header ──
st.markdown("""
<div class="labri-header">
    <h1>LABRI</h1>
    <p>Boletim Diário de Curadoria & Relevância Multidisciplinar</p>
</div>
""", unsafe_allow_html=True)


# ── Estado Inicial vs Resultado ──
if "fichas" not in st.session_state:
    st.session_state["fichas"] = []

# Executar pipeline
if gerar_btn and api_key:
    config = montar_config(api_key)
    fichas = executar_pipeline(config)
    if fichas:
        st.session_state["fichas"] = fichas
        st.balloons()
        st.rerun()

# ── Exibir resultados ──
fichas = st.session_state.get("fichas", [])

if not fichas:
    # Homepage / Landing
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("### 📡 Levantamento")
        st.markdown(
            "Coleta automática de matérias das últimas **24 horas** de "
            "**DW Brasil**, **The Conversation** e **BBC News Brasil** "
            "via feeds RSS/Atom."
        )
    with col2:
        st.markdown("### 🤖 Curadoria com IA")
        st.markdown(
            "O agente **Gemini** analisa cada matéria individualmente, "
            "gerando resumos factuais de 5 linhas, impactos e "
            "transbordamentos intersetoriais."
        )
    with col3:
        st.markdown("### 📊 Ranking Diário")
        st.markdown(
            "Avaliação comparativa de **1 a 10** do conjunto de notícias, "
            "com justificativa analítica de relevância e "
            "critérios multidisciplinares."
        )

    st.markdown("---")
    st.info(
        "👈 Clique em **🚀 Gerar Boletim Diário** na barra lateral para começar. "
        "O processo leva alguns minutos dependendo do volume de notícias."
    )
    st.stop()


# ═══════════════════════════════════════════════════════════
# DASHBOARD DE RESULTADOS
# ═══════════════════════════════════════════════════════════

# Calcular estatísticas
total = len(fichas)
notas = [f.get("nota_relevancia", 5) for f in fichas]
media_nota = round(sum(notas) / len(notas), 1) if notas else 0
destaques_count = sum(1 for n in notas if n >= 9)
alta_count = sum(1 for n in notas if 7 <= n <= 8)

# Agrupar por editoria
areas_map = defaultdict(list)
for f in fichas:
    area = f.get("tema_principal", "Geral")
    areas_map[area].append(f)

# Stats
st.markdown(f"""
<div class="stat-row">
    <div class="stat-card">
        <div class="stat-value">{total}</div>
        <div class="stat-label">Matérias Analisadas</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{media_nota}</div>
        <div class="stat-label">Nota Média do Dia</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{destaques_count}</div>
        <div class="stat-label">Destaques (9-10)</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{alta_count}</div>
        <div class="stat-label">Alta Prioridade (7-8)</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{len(areas_map)}</div>
        <div class="stat-label">Editorias Cobertas</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ── Filtros ──
st.markdown("---")
col_filtro1, col_filtro2 = st.columns([3, 2])

with col_filtro1:
    busca = st.text_input(
        "🔍 Pesquisar",
        placeholder="Título, atores, tema ou palavra-chave...",
        label_visibility="collapsed",
    )

with col_filtro2:
    areas_disponiveis = ["Todas"] + sorted(areas_map.keys())
    filtro_area = st.selectbox("Filtrar por editoria:", areas_disponiveis)

# Aplicar filtros
fichas_filtradas = fichas
if filtro_area != "Todas":
    fichas_filtradas = [f for f in fichas_filtradas if f.get("tema_principal", "") == filtro_area]
if busca:
    busca_lower = busca.lower()
    fichas_filtradas = [
        f for f in fichas_filtradas
        if busca_lower in f.get("titulo", "").lower()
        or busca_lower in f.get("acontecimento_central", "").lower()
        or busca_lower in f.get("atores_principais", "").lower()
        or busca_lower in f.get("resumo_factual", "").lower()
    ]


# ── Destaques do Dia ──
destaques = [f for f in fichas_filtradas if f.get("nota_relevancia", 0) >= 8 or f.get("ranking_posicao", 99) <= 5]
destaques.sort(key=lambda x: (x.get("ranking_posicao", 999), -x.get("nota_relevancia", 0)))
destaques = destaques[:8]

if destaques:
    st.markdown("## ⭐ Destaques do Dia")
    for n in destaques:
        render_noticia_card(n, is_destaque=True)
        with st.expander(f"📊 Ver análise completa — {n.get('titulo', '')[:70]}"):
            render_analise_completa(n)


# ── Por Editoria ──
st.markdown("---")
st.markdown("## 📰 Por Editoria")

# Agrupar fichas filtradas por editoria
areas_filtradas = defaultdict(list)
for f in fichas_filtradas:
    area = f.get("tema_principal", "Geral")
    areas_filtradas[area].append(f)

for area in sorted(areas_filtradas.keys()):
    noticias_area = sorted(areas_filtradas[area], key=lambda x: x.get("ranking_posicao", 999))
    with st.expander(f"**{area}** ({len(noticias_area)} matéria{'s' if len(noticias_area) > 1 else ''})", expanded=True):
        for n in noticias_area:
            render_noticia_card(n)
            with st.expander(f"📊 Análise — {n.get('titulo', '')[:60]}", expanded=False):
                render_analise_completa(n)


# ── Nota Editorial ──
st.markdown("""
<div class="editorial-note">
    <h4>📌 Nota Metodológica — Sistema de Relevância Diária (1 a 10)</h4>
    <p>
        As notas de Relevância Diária (1 a 10) foram atribuídas após a análise comparativa de todo o conjunto 
        de notícias publicadas nas últimas 24 horas por <strong>DW Brasil</strong>, 
        <strong>The Conversation Brasil</strong> e <strong>BBC News Brasil</strong>. 
        A escala reflete a prioridade relativa dos acontecimentos dentro deste ciclo diário específico, 
        avaliando Impacto, Abrangência, Transbordamento e Valor Contextual.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")
st.markdown(
    "<p style='text-align: center; font-size: 0.8rem; color: #94a3b8;'>"
    "<strong>LABRI</strong> · Sistema de Relevância Diária · "
    f"Boletim gerado em {datetime.now().strftime('%d/%m/%Y')} às {datetime.now().strftime('%H:%M')}"
    "</p>",
    unsafe_allow_html=True,
)
