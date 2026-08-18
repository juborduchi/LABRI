"""
Article Reader — Etapa 1 do LABRI (sub-módulo)
Acessa a URL de cada notícia e extrai o texto completo do artigo
para que o agente possa fazer uma avaliação qualitativa aprofundada.
"""

import httpx
from bs4 import BeautifulSoup, Tag
import re


# Seletores CSS a tentar, em ordem de prioridade
_SELETORES_CONTEUDO = [
    "article",
    "main",
    "[data-component='text-block']",   # BBC
    ".article__body",                   # DW
    ".content-text",
    ".article-body",
    ".entry-content",
    ".post-content",
    "#content",
    ".field-items",                     # Agência Brasil
    ".content",
]

# Tags que normalmente não contêm conteúdo editorial relevante
_TAGS_IGNORAR = {
    "nav", "header", "footer", "aside", "script",
    "style", "form", "button", "noscript", "iframe",
    "figure", "figcaption", "picture",
}

# Limite de caracteres enviados ao agente (evita exceder token limit da API)
_LIMITE_CHARS = 8000


class ArticleReader:
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "pt-BR,pt;q=0.9",
        }

    def ler(self, url: str) -> str:
        """
        Tenta ler o conteúdo completo do artigo na URL.
        Retorna o texto extraído, ou string vazia se falhar.
        """
        try:
            html = self._buscar_html(url)
            texto = self._extrair_texto(html)
            return texto[:_LIMITE_CHARS]
        except Exception:
            return ""

    def _buscar_html(self, url: str) -> str:
        """Baixa o HTML da página."""
        with httpx.Client(
            timeout=self.timeout,
            follow_redirects=True,
            headers=self.headers,
        ) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.text

    def _extrair_texto(self, html: str) -> str:
        """
        Extrai o texto principal do artigo a partir do HTML.
        Tenta seletores específicos antes de fazer extração genérica.
        """
        soup = BeautifulSoup(html, "html.parser")

        # Remove tags que não são conteúdo editorial
        for tag in soup.find_all(_TAGS_IGNORAR):
            tag.decompose()

        # Tenta seletores em ordem de prioridade
        for seletor in _SELETORES_CONTEUDO:
            elemento = soup.select_one(seletor)
            if elemento and isinstance(elemento, Tag):
                texto = self._texto_limpo(elemento)
                if len(texto) > 200:  # Conteúdo mínimo para ser útil
                    return texto

        # Fallback: extrai todo o body
        body = soup.find("body")
        if body:
            return self._texto_limpo(body)

        return soup.get_text(separator="\n")

    @staticmethod
    def _texto_limpo(elemento: Tag) -> str:
        """Extrai texto de um elemento HTML, limpando espaços e linhas vazias."""
        texto = elemento.get_text(separator="\n")
        linhas = [linha.strip() for linha in texto.splitlines()]
        linhas = [linha for linha in linhas if len(linha) > 20]
        texto = "\n".join(linhas)
        texto = re.sub(r"\n{3,}", "\n\n", texto)
        return texto.strip()
