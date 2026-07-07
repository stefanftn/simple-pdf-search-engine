import os
import re

import parser
from graph import Node
import graph
from trie import Trie
import trie

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRIE_PATH = os.path.join(BASE_DIR, "trie.pkl")
GRAPH_PATH = os.path.join(BASE_DIR, "graph.pkl")
PDF_PATH = os.path.join(BASE_DIR, "file.pdf")


def not_operation(nodes, word):
    nodes[:] = [node for node in nodes if word not in node.required_word_number]


def and_operation(nodes, word):
    nodes[:] = [node for node in nodes if word in node.required_word_number]


def operations(nodes, user_input):
    while 'not' in user_input:
        index = user_input.index('not') + 1
        not_operation(nodes, user_input[index])
        user_input.pop(index)
        user_input.pop(index - 1)

    while 'and' in user_input:
        support = [False, True, False]
        index = user_input.index('and')
        if index + 1 < len(user_input) and user_input[index + 1] not in ['and', 'or']:
            and_operation(nodes, user_input[index + 1])
            support[0] = True
        if index - 1 > -1 and user_input[index - 1] != 'or':
            and_operation(nodes, user_input[index - 1])
            support[2] = False

        if support[0]:
            user_input.pop(index - 1)
        if support[1]:
            user_input.pop(index)
        if support[2]:
            user_input.pop(index + 1)


def search_with_operations(words_trie, pages_graph, user_input):
    words = [elem for elem in user_input if elem not in ['and', 'or', 'not']]
    graph.calculate_values(words_trie, pages_graph, words)

    nodes = [node for node in pages_graph.values()
             if node.value != 0 and len(node.required_word_number) != 0]
    nodes = sorted(nodes, key=lambda node: node.value, reverse=True)
    operations(nodes, user_input)
    return nodes


def search_phrase(words_trie, pages_graph, phrase):
    nodes = words_trie.search_phrase(phrase)
    for node in nodes:
        pages_graph[node[0]].value = (100 + len(pages_graph[node[0]].references_to_page))
        if 'phrase' in pages_graph[node[0]].required_word_number:
            pages_graph[node[0]].required_word_number['phrase'].append(node)
        else:
            pages_graph[node[0]].required_word_number['phrase'] = [node]

    nodes = [pages_graph[node[0]] for node in nodes]
    nodes = sorted(nodes, key=lambda node: node.value, reverse=True)
    return nodes


def search(words_trie, pages_graph, user_input):
    graph.calculate_values(words_trie, pages_graph, user_input)

    nodes = [node for node in pages_graph.values()
             if node.value != 0 and len(node.required_word_number) != 0]
    nodes = sorted(nodes, key=lambda node: node.value, reverse=True)
    return nodes


def main():
    while True:
        words_trie = trie.load_trie(TRIE_PATH)
        pages_graph = graph.load_graph(GRAPH_PATH)
        user_input = input("Unos [ENTER za izlaz]: ").lower()
        if user_input == "":
            break

        autocomplete = user_input[-1] == "*"
        phrase = (user_input.startswith("'") and user_input.endswith("'")) or (
                user_input.startswith('"') and user_input.endswith('"'))

        user_input = re.sub(r'[^a-zA-Z0-9\s]', '', user_input)

        if " and " in user_input or " or " in user_input or " not " in user_input:
            nodes = search_with_operations(words_trie, pages_graph, user_input.split())
        elif autocomplete:
            print(words_trie.find_words_with_prefix(user_input))
            nodes = []
        elif phrase:
            nodes = search_phrase(words_trie, pages_graph, user_input)
        else:
            nodes = search(words_trie, pages_graph, user_input.split())

        i = 0
        while i < len(nodes):
            print(f"Rezulat {i+1}, stranica {nodes[i].id + 1}")
            for word in nodes[i].required_word_number:
                page = nodes[i].required_word_number[word][0][0]
                row = nodes[i].required_word_number[word][0][1]
                print(parser.get_line_from_pdf(PDF_PATH, page, row))
                break
            print("=" * 40)
            i += 1

            if i % 5 == 0:
                option = input("Da li želite još rezultata? [da/ne] ")
                while option.strip().lower() not in ['ne', 'da']:
                    print("Pogrešan unos, pokušajte ponovo.")
                    option = input("Da li želite još rezultata? [da/ne] ")
                if option == 'ne':
                    break


if __name__ == '__main__':
    main()
