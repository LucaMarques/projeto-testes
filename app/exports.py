"""Generate complete downloads in memory before sending a successful response."""
import csv
from io import BytesIO, StringIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def date_text(value):
    return "/".join(value[:10].split("-")[::-1]) if value else "Não informado"


def money(value):
    return "R$ " + f"{float(value):,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def service_fields(row, individual=False):
    return {"Nome": row["nome"], "Descrição": row["descricao"], "Tipo": row["tipo_servico"],
            "Periodicidade": "Não recorrente" if individual and not row["periodicidade"] else f'{row["periodicidade"]} dias',
            "Status": row["status"], "Data de início": date_text(row["data_inicio"]),
            "Última realização": date_text(row.get("data_ultima_realizacao")),
            "Próxima execução": date_text(row["proxima_execucao"]) if row["proxima_execucao"] else "Não se aplica",
            "Ativos": ", ".join(a["id"]+" — "+a["nome"] for a in row["ativos_detalhes"]) or "Nenhum ativo associado"}


def order_fields(row, extended=False):
    fields = {"ID": row["id"], "Serviço": row["servico_nome"], "Prestador": row["prestador"].get("nome", "Não informado"),
              "Abertura": date_text(row["data_abertura"]), "Prevista": date_text(row["data_prevista"]),
              "Conclusão": date_text(row.get("data_conclusao")), "Custo": money(row["custo"]), "Status": row["status"]}
    if extended:
        fields.update({"Descrição": row["descricao"], "Solicitante": row["solicitante"].get("nome") or "Não informado"})
    return fields


def pdf_bytes(title, sections):
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles["BodyText"].fontSize = 9
    styles["BodyText"].leading = 13
    story = [Paragraph(escape(title), styles["Title"]), Spacer(1, 14)]
    for heading, fields in sections:
        story.append(Paragraph(escape(str(heading)), styles["Heading2"]))
        for label, value in fields.items():
            story.append(Paragraph(f"<b>{escape(str(label))}:</b> {escape(str(value))}", styles["BodyText"]))
        story.append(Spacer(1, 12))
    def footer(canvas, doc):
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(36, 22, "BVapp · Ambiente didático · Dados fictícios")
        canvas.drawRightString(A4[0]-36, 22, str(doc.page))
    SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=42).build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()


def csv_bytes(rows):
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), delimiter=";")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8-sig")
