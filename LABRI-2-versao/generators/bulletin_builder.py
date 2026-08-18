"""
Bulletin Builder — Etapa 3 do LABRI
Organiza as fichas curadas pelo agente em áreas/editorias jornalísticas tradicionais,
destaques do ranking diário (1 a 10) e notas analíticas sobre o conjunto de 24 horas.
"""

from collections import defaultdict


_AREAS_JORNALISTICAS = [
    "Política",
    "Relações Internacionais",
    "Economia",
    "Sociedade",
    "Cultura",
    "Esportes",
    "Ciência",
    "Tecnologia",
    "Meio Ambiente",
    "Saúde Pública",
    "Educação",
    "Segurança e Defesa",
    "Geral",
]

_BADGES = {
    "dw":              {"label": "DW Brasil",               "classe": "badge-dw"},
    "theconversation": {"label": "The Conversation Brasil", "classe": "badge-theconversation"},
    "bbc":             {"label": "BBC News Brasil",         "classe": "badge-bbc"},
}


class BulletinBuilder:

    def construir(self, fichas: list[dict]) -> dict:
        """Organiza as fichas ranqueadas em editorias e destaques."""
        if not fichas:
            return {"destaques": [], "editorias": [], "todas": [], "nota_editorial": "", "total": 0, "estatisticas": {}}

        fichas_enriquecidas = [self._enriquecer(f) for f in fichas]
        fichas_marcadas = self._marcar_convergencias(fichas_enriquecidas)

        destaques = self._selecionar_destaques(fichas_marcadas)
        editorias = self._agrupar_por_area(fichas_marcadas)
        nota = self._gerar_nota_editorial(fichas_marcadas)
        stats = self._calcular_estatisticas(fichas_marcadas)

        return {
            "destaques":      destaques,
            "editorias":      editorias,
            "todas":          fichas_marcadas,
            "nota_editorial": nota,
            "total":          len(fichas_marcadas),
            "estatisticas":   stats,
        }

    def _enriquecer(self, ficha: dict) -> dict:
        """Adiciona badge visual, classe de nota e normaliza editoria."""
        fonte_id = ficha.get("fonte_id", "")
        badge = _BADGES.get(fonte_id, {"label": ficha.get("fonte_nome", ""), "classe": "badge-outro"})
        area_norm = self._normalizar_area(ficha.get("tema_principal", "Geral"))
        
        nota = ficha.get("nota_relevancia", 5)
        if nota >= 9:
            classe_nota = "nota-destaque"
        elif nota >= 7:
            classe_nota = "nota-alta"
        elif nota >= 5:
            classe_nota = "nota-media"
        else:
            classe_nota = "nota-baixa"

        return {
            **ficha,
            "badge_label": badge["label"],
            "badge_classe": badge["classe"],
            "classe_nota": classe_nota,
            "area_jornalistica": area_norm,
        }

    def _marcar_convergencias(self, fichas: list[dict]) -> list[dict]:
        """Identifica áreas cobertas simultaneamente por múltiplos veículos."""
        por_area: dict[str, list[str]] = defaultdict(list)
        for f in fichas:
            area = f.get("area_jornalistica", "Geral")
            fonte = f.get("fonte_nome", "")
            if fonte not in por_area[area]:
                por_area[area].append(fonte)

        resultado = []
        for f in fichas:
            area = f.get("area_jornalistica", "Geral")
            fontes_na_area = por_area[area]
            if len(fontes_na_area) > 1:
                outras = [fn for fn in fontes_na_area if fn != f.get("fonte_nome")]
                f = {**f, "convergencia": True, "convergencia_fontes": outras}
            else:
                f = {**f, "convergencia": False, "convergencia_fontes": []}
            resultado.append(f)
        return resultado

    def _selecionar_destaques(self, fichas: list[dict]) -> list[dict]:
        """Seleciona as notícias de maior relevância diária (Notas 9-10 ou top ranking)."""
        destaques = [
            f for f in fichas
            if f.get("nota_relevancia", 0) >= 8 or f.get("ranking_posicao", 99) <= 5
        ]
        destaques.sort(key=lambda f: (f.get("ranking_posicao", 999), -f.get("nota_relevancia", 0)))
        return destaques[:8]

    def _agrupar_por_area(self, fichas: list[dict]) -> list[dict]:
        """Agrupa as fichas por editoria jornalística, ordenando pelo ranking diário."""
        grupos: dict[str, list[dict]] = defaultdict(list)
        for f in fichas:
            area = f.get("area_jornalistica", "Geral")
            grupos[area].append(f)

        editorias = []
        for area in _AREAS_JORNALISTICAS:
            if area in grupos:
                noticias_ordenadas = sorted(grupos[area], key=lambda x: x.get("ranking_posicao", 999))
                editorias.append({
                    "nome": area,
                    "slug": area.lower().replace(" ", "-").replace("&", "e"),
                    "noticias": noticias_ordenadas,
                    "qtd": len(noticias_ordenadas)
                })

        areas_set = set(_AREAS_JORNALISTICAS)
        for area, itens in grupos.items():
            if area not in areas_set:
                editorias.append({
                    "nome": area,
                    "slug": area.lower().replace(" ", "-"),
                    "noticias": sorted(itens, key=lambda x: x.get("ranking_posicao", 999)),
                    "qtd": len(itens)
                })

        return editorias

    @staticmethod
    def _normalizar_area(tema: str) -> str:
        """Mapeia o tema principal para uma editoria padrão de jornal."""
        t = tema.lower().strip()
        if any(w in t for w in ["politica", "política", "eleiç", "governo", "congresso", "parlamento"]):
            return "Política"
        if any(w in t for w in ["relações internacionais", "relacoes internacionais", "geopolit", "diplomacia", "guerra", "otan", "onu"]):
            return "Relações Internacionais"
        if any(w in t for w in ["economia", "mercado", "inflação", "pib", "finanças", "comércio", "indústria"]):
            return "Economia"
        if any(w in t for w in ["esporte", "futebol", "olimp", "atlet"]):
            return "Esportes"
        if any(w in t for w in ["cultura", "arte", "cinema", "música", "literatura", "teatro", "indústria criativa"]):
            return "Cultura"
        if any(w in t for w in ["tecnologia", "ia", "inteligência artificial", "digital", "ciber", "software", "redes"]):
            return "Tecnologia"
        if any(w in t for w in ["ciência", "ciencia", "pesquisa", "física", "astronomia", "biologia"]):
            return "Ciência"
        if any(w in t for w in ["meio ambiente", "clima", "ambiental", "biodiversidade", "desmatamento", "cop"]):
            return "Meio Ambiente"
        if any(w in t for w in ["saúde", "saude", "médic", "doença", "vacina", "epidemia", "oms"]):
            return "Saúde Pública"
        if any(w in t for w in ["educação", "educacao", "escola", "universidade", "ensino"]):
            return "Educação"
        if any(w in t for w in ["direitos humanos", "refugiad", "migraç", "indígena", "discriminaç"]):
            return "Direitos Humanos"
        if any(w in t for w in ["segurança", "defesa", "militar", "polícia", "armadas"]):
            return "Segurança e Defesa"
        if any(w in t for w in ["sociedade", "comportamento", "demografia", "cidades", "território"]):
            return "Sociedade"
        return "Geral"

    def _calcular_estatisticas(self, fichas: list[dict]) -> dict:
        """Calcula distribuição das notas de 1 a 10 no ciclo diário."""
        distribuicao = {"destaques": 0, "alta": 0, "media": 0, "baixa": 0, "descarte": 0}
        soma_notas = 0

        for f in fichas:
            nota = f.get("nota_relevancia", 5)
            soma_notas += nota
            if nota >= 9:
                distribuicao["destaques"] += 1
            elif nota >= 7:
                distribuicao["alta"] += 1
            elif nota >= 5:
                distribuicao["media"] += 1
            elif nota >= 3:
                distribuicao["baixa"] += 1
            else:
                distribuicao["descarte"] += 1

        media = round(soma_notas / len(fichas), 1) if fichas else 0.0

        return {
            "media_nota": media,
            "distribuicao": distribuicao,
        }

    def _gerar_nota_editorial(self, fichas: list[dict]) -> str:
        """Gera nota editorial sobre a hierarquia relativa do dia."""
        return (
            "As notas de Relevância Diária (1 a 10) foram atribuídas após a análise comparativa de todo o conjunto "
            "de notícias publicadas nas últimas 24 horas por <strong>DW Brasil</strong>, "
            "<strong>The Conversation Brasil</strong> e <strong>BBC News Brasil</strong>. "
            "A escala reflete a prioridade relativa dos acontecimentos dentro deste ciclo diário específico, "
            "avaliando Impacto, Abrangência, Transbordamento e Valor Contextual."
        )
