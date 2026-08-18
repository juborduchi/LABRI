"""
HTML Renderer — Etapa 3 do LABRI
Renderiza o boletim interativo em HTML usando Jinja2 e converte para PDF vetorial.
Garante nomes de arquivos com Data, Hora e Minuto (ex: boletim_2026-08-18_15h30.pdf).
"""

from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
import subprocess
import os


class HTMLRenderer:
    def __init__(self):
        template_dir = Path(__file__).parent / "templates"
        self.env = Environment(loader=FileSystemLoader(str(template_dir)))

    def gerar_pdf(self, boletim: dict, config: dict) -> tuple[str, str]:
        """
        Renderiza o boletim em HTML e converte para PDF.
        Retorna uma tupla: (caminho_pdf, caminho_html).
        """
        agora = datetime.now()
        contexto = {
            **boletim,
            "data_geracao": agora.strftime("%d/%m/%Y"),
            "hora_geracao": agora.strftime("%H:%M"),
            "dia_semana":   self._dia_semana(agora),
        }

        template = self.env.get_template("boletim.html")
        html_content = template.render(**contexto)

        pasta_saida = Path(config["saida"]["pasta"])
        pasta_saida.mkdir(parents=True, exist_ok=True)

        # Nomenclatura com Ano-Mês-Dia_HorahMinuto
        timestamp_str = agora.strftime("%Y-%m-%d_%Hh%M")
        nome_base = f"boletim_{timestamp_str}"
        html_path = pasta_saida / f"{nome_base}.html"
        pdf_path  = pasta_saida / f"{nome_base}.pdf"

        # Salva a versão interativa em HTML
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        # Converte para PDF via browser headless (Edge / Chrome nativo do Windows)
        pdf_gerado = self._converter_via_browser(html_path, pdf_path)
        if not pdf_gerado:
            try:
                from weasyprint import HTML as WeasyHTML
                WeasyHTML(filename=str(html_path)).write_pdf(str(pdf_path))
                pdf_gerado = True
            except Exception:
                pass

        caminho_pdf_final = str(pdf_path.resolve()) if pdf_gerado else ""
        caminho_html_final = str(html_path.resolve())

        return (caminho_pdf_final, caminho_html_final)

    def _converter_via_browser(self, html_path: Path, pdf_path: Path) -> bool:
        """Converte HTML para PDF usando Microsoft Edge ou Chrome headless (Windows e Linux/Colab)."""
        candidatos = [
            # Windows
            os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"),
            # Linux / Google Colab
            "/usr/bin/google-chrome",
            "/usr/bin/google-chrome-stable",
            "/usr/bin/chromium-browser",
            "/usr/bin/chromium",
            "/snap/bin/chromium",
        ]

        executavel = next((c for c in candidatos if os.path.exists(c)), None)
        if not executavel:
            return False

        try:
            uri = html_path.resolve().as_uri()
            comando = [
                executavel,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--run-all-compositor-stages-before-draw",
                "--no-pdf-header-footer",
                f"--print-to-pdf={str(pdf_path.resolve())}",
                uri
            ]
            subprocess.run(comando, capture_output=True, timeout=45)
            if pdf_path.exists() and pdf_path.stat().st_size > 1000:
                return True
        except Exception:
            pass

        return False

    @staticmethod
    def _dia_semana(dt: datetime) -> str:
        dias = ["Segunda-feira", "Terça-feira", "Quarta-feira",
                "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
        return dias[dt.weekday()]
