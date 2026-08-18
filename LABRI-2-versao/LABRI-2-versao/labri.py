#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════╗
║  LABRI — Monitoramento e Curadoria Multidisciplinar       ║
║  Sistema de Relevância Diária (Escala 1 a 10)           ║
║  Execução Manual: python labri.py                        ║
╚══════════════════════════════════════════════════════════╝

Fluxo:
  1. Levantamento  — Coleta todas as matérias das últimas 24h (DW, The Conversation, BBC)
  2. Curadoria     — [Passo A] Análise individual detalhada (resumos de 5 linhas)
                   — [Passo B] Comparação, Ranking (1 a N) e Notas de Relevância (1 a 10)
  3. Automação     — Gera Boletim Interativo em HTML e versão para impressão em PDF
"""

import sys
import os

# Garante compatibilidade de encoding UTF-8 no terminal Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import yaml
from pathlib import Path
from datetime import datetime

from collectors.rss_collector import RSSCollector
from collectors.article_reader import ArticleReader
from agent.curator import Curator
from generators.bulletin_builder import BulletinBuilder
from generators.html_renderer import HTMLRenderer


def carregar_config() -> dict:
    """Carrega e valida o arquivo config.yaml."""
    config_path = Path("config.yaml")
    if not config_path.exists():
        print("❌ Arquivo config.yaml não encontrado na pasta do projeto.")
        print("   Certifique-se de estar executando o script de dentro da pasta LABRI/")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if config.get("gemini", {}).get("api_key") == "COLE_SUA_CHAVE_AQUI":
        print("❌ Chave de API do Gemini não configurada.")
        print("   Abra o arquivo config.yaml e substitua COLE_SUA_CHAVE_AQUI pela sua chave.")
        print("   Sua chave pode ser obtida em: https://aistudio.google.com/apikey")
        sys.exit(1)

    return config


def main():
    agora = datetime.now()

    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  📰  LABRI — Sistema de Relevância Diária (Escala 1-10)   ║")
    print(f"║  {agora.strftime('%A, %d/%m/%Y às %H:%M'):<55} ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()

    config = carregar_config()

    # ── Etapa 1: Levantamento ──────────────────────────────
    print("[1/3] Coletando todas as notícias das últimas 24h...")
    collector = RSSCollector(config)
    noticias_brutas = collector.coletar()

    if not noticias_brutas:
        print("\n⚠️  Nenhuma notícia encontrada nas últimas 24h.")
        print("   Verifique sua conexão com a internet e tente novamente.")
        sys.exit(0)

    total = len(noticias_brutas)
    por_fonte: dict[str, int] = {}
    for n in noticias_brutas:
        por_fonte[n["fonte_nome"]] = por_fonte.get(n["fonte_nome"], 0) + 1
    for fonte, qtd in por_fonte.items():
        print(f"   ✓ {fonte}: {qtd} matéria(s)")
    print(f"   ─────────────────────────────────────────")
    print(f"   Total: {total} matérias coletadas")

    # ── Etapa 2: Curadoria e Ranking Comparativo (1 a 10) ──
    print(f"\n[2/3] Agente analisando matérias (Resumos 5 linhas & Impactos)...")
    reader  = ArticleReader()
    curator = Curator(config)
    fichas_individuais = []

    for i, noticia in enumerate(noticias_brutas, 1):
        titulo_curto = noticia["titulo"][:50]
        print(f"   [{i:02d}/{total:02d}] {titulo_curto}{'...' if len(noticia['titulo']) > 50 else ''}", end=" ", flush=True)

        conteudo = reader.ler(noticia["url"])
        ficha = curator.analisar_materia(noticia, conteudo)
        fichas_individuais.append(ficha)
        print(f"-> [OK | {ficha.get('tema_principal', 'Geral')}]")

    print(f"\n   -> Comparando acontecimentos e estabelecendo Ranking Diário (Escala 1 a 10)...", end=" ", flush=True)
    fichas_ranqueadas = curator.ranquear_e_pontuar_conjunto(fichas_individuais)
    print(f"[OK]")

    # ── Etapa 3: Geração do Boletim (PDF + HTML) ──────────
    print(f"\n[3/3] Gerando Boletim com Tabelas Padronizadas...")
    builder  = BulletinBuilder()
    boletim  = builder.construir(fichas_ranqueadas)
    renderer = HTMLRenderer()
    caminho_pdf, caminho_html = renderer.gerar_pdf(boletim, config)

    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  ✅  BOLETIM GERADO COM SUCESSO!                          ║")
    if caminho_pdf:
        print(f"║  📄  PDF:  {Path(caminho_pdf).name:<47} ║")
    print(f"║  🌐  HTML: {Path(caminho_html).name:<47} ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print(f"   Diretório de saída: {Path(caminho_html).parent.resolve()}")
    print()


if __name__ == "__main__":
    main()
