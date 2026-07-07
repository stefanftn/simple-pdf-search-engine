import pymupdf
import os
import shutil
import re


def get_line_from_pdf(pdf_file_path, page_index, row_index):
    pdf = pymupdf.open(pdf_file_path)

    if page_index < 0 or page_index >= len(pdf):
        raise ValueError("Page index out of range")

    page = pdf[page_index]
    text = page.get_text("text")

    lines = text.split('\n')
    filtered_lines = [re.sub(r'[^a-zA-Z0-9\s]', '', line) for line in lines]

    if row_index < 0 or row_index >= len(filtered_lines):
        raise ValueError("Row index out of range")

    pdf.close()

    return filtered_lines[row_index]


def parse_pdf_to_txt(pdf_file_path, dir_path):
    pdf = pymupdf.open(pdf_file_path)

    try:
        os.mkdir(dir_path)
    except FileExistsError:
        shutil.rmtree(dir_path)
        os.mkdir(dir_path)

    for page_num in range(len(pdf)):
        text = pdf[page_num].get_text("text")
        filtered_text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        file_path = os.path.join(dir_path, f"{page_num}.txt")
        with open(file_path, "w", encoding="utf-8") as file:
            for line in filtered_text.split('\n'):
                file.write(line + "\n")

    pdf.close()
