import os
from datetime import datetime
import pandas as pd
from openai import OpenAI

def init_environment():
    possible_paths = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "/Library/Fonts/Arial.ttf"
    ]
    font_path = "Helvetica"
    for path in possible_paths:
        if os.path.exists(path):
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            pdfmetrics.registerFont(TTFont('RussianArial', path))
            font_path = 'RussianArial'
            break
    return font_path

def generate_kp_text(client, company_name, contact_person, needs, budget):
    system_instruction = (
        "Ты — профессиональный B2B-копирайтер. Твоя задача — составить коммерческое предложение на русском языке. "
        "Пиши в деловом стиле, структурированно, без использования символов Markdown (не используй звездочки **)."
    )
    user_prompt = f"Клиент: {company_name}, Контакт: {contact_person}, Задачи: {needs}, Бюджет: {budget}"
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content

def create_pdf(filename, text, font_name):
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import ParagraphStyle
    
    doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    custom_style = ParagraphStyle(name='RuStyle', fontName=font_name, fontSize=10, leading=14, spaceAfter=10)
    
    story = []
    clean_text = text.replace("**", "").replace("*", "")
    for para in clean_text.split('\n'):
        if para.strip():
            story.append(Paragraph(para.strip(), custom_style))
            story.append(Spacer(1, 4))
    doc.build(story)

def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Ошибка: Настройте переменную окружения OPENAI_API_KEY")
        return
    client = OpenAI(api_key=api_key)
    font_name = init_environment()
    df_clients = pd.read_csv('clients.csv', encoding='utf-8')
    
    for index, row in df_clients.iterrows():
        comp_name = row['Название компании']
        folder_name = comp_name.replace('"', '').replace("'", "").replace(" ", "_")
        if not os.path.exists(folder_name):
            os.makedirs(folder_name)
        kp_text = generate_kp_text(client, comp_name, row['Контактное лицо'], row['Потребности клиента'], row['Бюджет'])
        pdf_filename = f"{folder_name}/Коммерческое_предложение_{folder_name}.pdf"
        create_pdf(pdf_filename, kp_text, font_name)
        print(f"Обработана компания: {comp_name}")

if __name__ == "__main__":
    main()
