"""
RSS & Web Collector — Etapa 1 do LABRI
Coleta notícias das últimas 24h via feeds RSS/Atom ou portais das três fontes:
- DW Brasil
- The Conversation Brasil
- BBC News Brasil
"""

import sys
import re
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import feedparser
import httpx
from bs4 import BeautifulSoup
from dateutil import parser as dateparser


class RSSCollector:
    def __init__(self, config: dict):
        self.config = config
        self.janela_horas = config["coleta"]["janela_horas"]
        self.max_por_fonte = config["coleta"].get("max_noticias_por_fonte", 30)
        self.timeout = config["coleta"].get("timeout_segundos", 25)
        self.limite_tempo = datetime.now(timezone.utc) - timedelta(hours=self.janela_horas)
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml,application/atom+xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        }

    def coletar(self) -> list[dict]:
        """Coleta notícias de todas as fontes configuradas."""
        todas = []
        for fonte in self.config["fontes"]:
            nome = fonte['nome']
            print(f"   Coletando {nome}...", end=" ", flush=True)
            noticias = self._coletar_fonte(fonte)
            print(f"[OK] {len(noticias)} noticias encontradas")
            todas.extend(noticias)

        # Salva cópia bruta para arquivo com data, hora e minuto
        self._salvar_raw(todas)
        return todas

    def _coletar_fonte(self, fonte: dict) -> list[dict]:
        """Tenta RSS/Atom e faz fallback para web se configurado."""
        urls_vistas = set()
        noticias = []

        # 1. Tenta feeds RSS / Atom
        for url in fonte.get("rss_urls", []):
            try:
                feed = self._parsear_feed(url)
                if feed and feed.entries:
                    novas = self._filtrar_e_normalizar(feed.entries, fonte)
                    for n in novas:
                        if n["url"] not in urls_vistas:
                            urls_vistas.add(n["url"])
                            noticias.append(n)
            except Exception:
                continue

        # 2. Se não encontrou notícias suficientes via RSS e tem web_url configurada
        if len(noticias) < 5 and fonte.get("web_url"):
            try:
                noticias_web = self._coletar_web(fonte)
                for n in noticias_web:
                    if n["url"] not in urls_vistas:
                        urls_vistas.add(n["url"])
                        noticias.append(n)
            except Exception:
                pass

        return noticias[:self.max_por_fonte]

    def _parsear_feed(self, url: str) -> feedparser.FeedParserDict:
        """Baixa e parseia um feed RSS ou Atom."""
        with httpx.Client(timeout=self.timeout, follow_redirects=True, headers=self.headers) as client:
            resp = client.get(url)
            resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        return feed if feed.entries else None

    def _coletar_web(self, fonte: dict) -> list[dict]:
        """Extrai notícias diretamente do portal da fonte (ex: DW Brasil ou The Conversation)."""
        with httpx.Client(timeout=self.timeout, follow_redirects=True, headers=self.headers) as client:
            resp = client.get(fonte["web_url"])
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        resultado = []
        links_vistos = set()
        agora = datetime.now()

        for a in soup.find_all("a", href=True):
            href = a["href"]
            titulo = self._limpar_texto(a.get_text())
            if len(titulo) < 25:
                continue

            full_url = href if href.startswith("http") else f"{fonte['web_url'].rstrip('/')}/{href.lstrip('/')}"
            
            # Filtra links válidos de artigos por fonte
            if fonte["id"] == "dw" and ("/pt-br/" not in href or "/a-" not in href):
                continue
            if fonte["id"] == "theconversation" and not re.search(r"-\d{5,8}$", href):
                continue

            if full_url in links_vistos:
                continue
            links_vistos.add(full_url)

            parent = a.find_parent(["article", "div", "li", "section"])
            desc = ""
            if parent:
                p = parent.find("p")
                if p:
                    desc = self._limpar_texto(p.get_text())

            resultado.append({
                "fonte_id": fonte["id"],
                "fonte_nome": fonte["nome"],
                "titulo": titulo,
                "url": full_url,
                "data": agora.strftime("%d/%m/%Y"),
                "horario": agora.strftime("%H:%M"),
                "data_iso": agora.isoformat(),
                "descricao": desc or titulo,
            })

        return resultado

    def _filtrar_e_normalizar(self, entradas: list, fonte: dict) -> list[dict]:
        """Filtra entradas pelas últimas 24h e normaliza o formato."""
        resultado = []
        for entrada in entradas:
            data = self._extrair_data(entrada)
            if data is None or data < self.limite_tempo:
                continue

            noticia = {
                "fonte_id":   fonte["id"],
                "fonte_nome": fonte["nome"],
                "titulo":     self._limpar_texto(getattr(entrada, "title", "")),
                "url":        getattr(entrada, "link", ""),
                "data":       data.strftime("%d/%m/%Y"),
                "horario":    data.strftime("%H:%M"),
                "data_iso":   data.isoformat(),
                "descricao":  self._extrair_descricao(entrada),
            }

            if noticia["titulo"] and noticia["url"]:
                resultado.append(noticia)

        return resultado

    def _extrair_data(self, entrada) -> datetime | None:
        """Extrai e normaliza a data de publicação de uma entrada RSS/Atom."""
        if hasattr(entrada, "published_parsed") and entrada.published_parsed:
            import time
            ts = time.mktime(entrada.published_parsed)
            return datetime.fromtimestamp(ts, tz=timezone.utc)

        if hasattr(entrada, "updated_parsed") and entrada.updated_parsed:
            import time
            ts = time.mktime(entrada.updated_parsed)
            return datetime.fromtimestamp(ts, tz=timezone.utc)

        raw = getattr(entrada, "published", None) or getattr(entrada, "updated", None)
        if raw:
            try:
                dt = dateparser.parse(raw)
                if dt and dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except Exception:
                pass
        return None

    def _extrair_descricao(self, entrada) -> str:
        """Extrai o lead/descrição do RSS, limpando tags HTML."""
        raw = (
            getattr(entrada, "summary", "")
            or getattr(entrada, "description", "")
            or ""
        )
        texto = BeautifulSoup(raw, "html.parser").get_text(separator=" ")
        return self._limpar_texto(texto)[:1000]

    @staticmethod
    def _limpar_texto(texto: str) -> str:
        """Remove espaços extras e caracteres indesejados."""
        texto = re.sub(r"\s+", " ", texto)
        return texto.strip()

    def _salvar_raw(self, noticias: list[dict]):
        """Salva as notícias brutas em JSON com data, hora e minuto no nome."""
        pasta = Path("data/raw")
        pasta.mkdir(parents=True, exist_ok=True)
        nome = f"coleta_{datetime.now().strftime('%Y-%m-%d_%Hh%M')}.json"
        with open(pasta / nome, "w", encoding="utf-8") as f:
            json.dump(noticias, f, ensure_ascii=False, indent=2)
