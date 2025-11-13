import fitz
from datetime import datetime

def annotate_pdf_with_table(output_pdf, all_params, score):
    # Créer un nouveau document PDF vide
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4 size in points (210x297 mm)

    # En-tête
    page.insert_text((50, 50), "Rapport d'Analyse Médicale", fontsize=24, fontname="Helvetica-Bold")
    page.insert_text((50, 80), f"Date : {datetime.now().strftime('%d/%m/%Y %H:%M')}", fontsize=12)
    page.insert_text((50, 100), f"Score d'urgence : {score:.2f} / 10", fontsize=16, fill=(1, 0, 0))

    # Tableau stylisé
    table_x = 50
    table_y = 140
    line_height = 25  # Increased for better spacing
    col_widths = [250, 120, 100]  # Adjusted widths for better fit
    total_width = sum(col_widths)
    headers = ["Paramètre", "Valeur", "Unité"]

    # Dessiner l'en-tête du tableau avec fond gris
    header_rect = (table_x, table_y - 5, table_x + total_width, table_y + line_height - 5)
    page.draw_rect(header_rect, color=(0, 0, 0), fill=(0.85, 0.85, 0.85), width=1)
    for i, header in enumerate(headers):
        page.insert_text((table_x + sum(col_widths[:i]), table_y + 2), header, fontsize=14, fontname="Helvetica-Bold")
    table_y += line_height

    # Remplir le tableau avec les données extraites
    for param, value, unit in all_params:
        row_rect = (table_x, table_y - 5, table_x + total_width, table_y + line_height - 5)
        page.draw_rect(row_rect, color=(0.7, 0.7, 0.7), fill=None, width=0.5)  # Light gray border, no fill
        page.insert_text((table_x + 5, table_y + 2), param, fontsize=12)  # Padding with +5
        page.insert_text((table_x + col_widths[0] + 5, table_y + 2), str(value), fontsize=12)
        page.insert_text((table_x + col_widths[0] + col_widths[1] + 5, table_y + 2), unit, fontsize=12)
        table_y += line_height

        # Ensure table doesn't overflow page
        if table_y > 750:  # Arbitrary cutoff before footer
            page = doc.new_page()
            table_y = 140

    # Note sur le modèle (footer)
    note_y = table_y + 20
    page.insert_text((50, note_y), "Note : Le score d'urgence est calculé avec un modèle (XGBoost) qui gère les paramètres manquants.", fontsize=10)
    page.insert_text((50, note_y + 15), "Les données ci-dessus reflètent uniquement les valeurs extraites du PDF.", fontsize=10)

    # Sauvegarder le PDF
    doc.save(output_pdf)