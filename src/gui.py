import os
import customtkinter
from customtkinter import CTkEntry, CTkButton, CTkFrame
import pymupdf
import re
from graph import Node
from trie import Trie
import main
import trie
import graph
import parser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRIE_PATH = os.path.join(BASE_DIR, "trie.pkl")
GRAPH_PATH = os.path.join(BASE_DIR, "graph.pkl")
PDF_PATH = os.path.join(BASE_DIR, "file.pdf")
RESULTS_PDF_PATH = os.path.join(BASE_DIR, "results.pdf")

index = 0
nodes = []


def download():
    global nodes, index
    i = index * 5

    pdf_document = pymupdf.open()
    page = pdf_document.new_page()

    font_size = 12
    text_y_position = 20
    while i < (index + 1) * 5 and i < len(nodes):
        result_text = f"Rezultat {i + 1} - Strana {nodes[i].id + 1}\n"

        string = "|"
        for word in nodes[i].required_word_number:
            page_num = nodes[i].required_word_number[word][0][0]
            row = nodes[i].required_word_number[word][0][1]
            string += parser.get_line_from_pdf(PDF_PATH, page_num, row)
            string += " | "

        result_text += string + "\n\n"
        page.insert_text((20, text_y_position), result_text, fontsize=font_size)
        text_y_position += 40

        if text_y_position > page.rect.height - 40:
            page = pdf_document.new_page()
            text_y_position = 20

        i += 1
    pdf_document.save(RESULTS_PDF_PATH)
    pdf_document.close()


def increase_index(table):
    global index
    if index * 5 < len(nodes):
        index += 1
        if len(nodes) > 0:
            show_nodes(table)


def decrease_index(table):
    global index
    if index > 0:
        index -= 1
        if len(nodes) > 0:
            show_nodes(table)


def show_did_you_mean(table, alternatives):
    for widget in table.winfo_children():
        widget.destroy()

    text = customtkinter.CTkEntry(table, width=740, height=40, justify='center',
                                  font=customtkinter.CTkFont(
                                      family="Helvetica", size=20, weight='bold'))
    text.insert(0, "Da li ste mislili?")
    text.configure(state="disabled")
    text.pack()

    for i in alternatives:
        text = customtkinter.CTkEntry(table, width=740, height=40, justify='center',
                                      font=customtkinter.CTkFont(
                                          family="Helvetica", size=20, weight='bold'))
        text.insert(0, i)
        text.configure(state="disabled")
        text.pack()


def show_autocomplete(table, autocomplete_list):
    for widget in table.winfo_children():
        widget.destroy()

    for i in autocomplete_list:
        text = customtkinter.CTkEntry(table, width=740, height=40, justify='center',
                                      font=customtkinter.CTkFont(
                                          family="Helvetica", size=20, weight='bold'))
        text.insert(0, i)
        text.configure(state="disabled")
        text.pack()


def show_nodes(table):
    global index, nodes
    i = index * 5

    for widget in table.winfo_children():
        widget.destroy()

    while i < (index + 1) * 5 and i < len(nodes):
        frame = customtkinter.CTkFrame(table, width=740, height=85)
        frame.pack(pady=5)

        result = customtkinter.CTkEntry(frame, width=370, height=20, justify='center',
                                        font=customtkinter.CTkFont(
                                            family="Helvetica", size=15, weight='bold'))
        result.insert(0, f"Rezultat {i + 1}")
        result.configure(state="disabled")
        result.place(x=0, y=0)

        page = customtkinter.CTkEntry(frame, width=370, height=20, justify='center',
                                      font=customtkinter.CTkFont(
                                          family="Helvetica", size=15, weight='bold'))
        page.insert(0, f"Strana {nodes[i].id + 1}")
        page.configure(state="disabled")
        page.place(x=371, y=0)

        string = ""
        for word in nodes[i].required_word_number:
            page = nodes[i].required_word_number[word][0][0]
            row = nodes[i].required_word_number[word][0][1]
            string += parser.get_line_from_pdf(PDF_PATH, page, row)
            string += " | "

        text = customtkinter.CTkEntry(frame, width=740, height=60, justify='center',
                                      font=customtkinter.CTkFont(
                                          family="Helvetica", size=20, weight='bold'))
        text.insert(0, string[:-3])
        text.configure(state="disabled")
        text.place(x=0, y=23)

        i += 1


def search_button(user_input, table):
    if user_input == "":
        return

    global index, nodes
    index = 0

    words_trie = trie.load_trie(TRIE_PATH)
    pages_graph = graph.load_graph(GRAPH_PATH)

    autocomplete = user_input[-1] == "*"
    phrase = (user_input.startswith("'") and user_input.endswith("'")) or (
            user_input.startswith('"') and user_input.endswith('"'))

    user_input = re.sub(r'[^a-zA-Z0-9\s]', '', user_input).lower()

    if " and " in user_input or " or " in user_input or " not " in user_input:
        nodes = main.search_with_operations(words_trie, pages_graph, user_input.split())
    elif autocomplete:
        autocomplete_list = words_trie.find_words_with_prefix(user_input)
        show_autocomplete(table, autocomplete_list)
        nodes = []
    elif phrase:
        nodes = main.search_phrase(words_trie, pages_graph, user_input)
    else:
        nodes = main.search(words_trie, pages_graph, user_input.split())

    if not autocomplete and len(nodes) > 0:
        show_nodes(table)
    elif len(nodes) == 0:
        alternatives = words_trie.suggest_alternatives(user_input.split()[0])
        show_did_you_mean(table, alternatives)


if __name__ == '__main__':
    customtkinter.set_appearance_mode("dark")
    customtkinter.set_default_color_theme("green")

    root = customtkinter.CTk()
    root.geometry("800x600")
    root.title("Search engine")

    entry = CTkEntry(root, width=750, height=50, font=("Helvetica", 30),
                     placeholder_text="Uneti željene termine: ")
    entry.pack(pady=10)

    button = CTkButton(root, width=750, height=50, font=("Helvetica", 30),
                       text="Pretraži", command=lambda: search_button(entry.get(), results))
    button.pack(pady=5)

    results = customtkinter.CTkScrollableFrame(root, width=750, height=330,
                                               label_text="Rezultati",
                                               label_font=customtkinter.CTkFont(
                                                   family="Helvetica", size=18))
    results.pack(pady=10)

    bottom = CTkFrame(root, width=750, height=70)
    bottom.pack()

    previous_btn = CTkButton(bottom, width=50, height=50, font=("Helvetica", 30),
                             text="<", command=lambda: decrease_index(results))
    previous_btn.pack(side=customtkinter.LEFT)
    next_btn = CTkButton(bottom, width=50, height=50, font=("Helvetica", 30),
                         text=">", command=lambda: increase_index(results))
    next_btn.pack(side=customtkinter.RIGHT)
    download_btn = CTkButton(bottom, width=50, height=50, font=("Helvetica", 30),
                             text="\u2B73", command=download)
    download_btn.pack(side=customtkinter.RIGHT)

    root.mainloop()
