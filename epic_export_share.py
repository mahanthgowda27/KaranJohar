# epic_export_share.py
# EPIC: Export & Sharing (RIO-4)
# Story: RIO-18 (Advanced Export Features)
# Assignee: Mahanth Gowda

from fpdf import FPDF
import os

EXPORT_DIR = "exports"
os.makedirs(EXPORT_DIR, exist_ok=True)

def export_recipe_pdf(recipe):
    filename = f"{recipe['title'].replace(' ','_')}.pdf"
    path = os.path.join(EXPORT_DIR, filename)

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, recipe["title"], ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Servings: {recipe['servings']}", ln=True)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Ingredients:", ln=True)

    pdf.set_font("Arial", "", 12)
    for ing in recipe["ingredients"]:
        pdf.multi_cell(0, 8, f"- {ing['name']} : {ing['quantity']} {ing['unit']}")

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Instructions:", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, recipe["instructions"])

    pdf.output(path)
    return path

def generate_share_text(recipe):
    text = f"Recipe: {recipe['title']}\n"
    text += f"Servings: {recipe['servings']}\n\nIngredients:\n"
    for ing in recipe["ingredients"]:
        text += f"- {ing['name']} : {ing['quantity']} {ing['unit']}\n"
    text += "\nInstructions:\n" + recipe["instructions"]
    return text
