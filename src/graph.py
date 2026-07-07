import os
import pickle
import re
from trie import make_trie, Trie


class Node(object):
    def __init__(self, page_id):
        self.id = page_id
        self.required_word_number = {}
        self.references_on_page = []
        self.references_to_page = []
        self.value = 0

    def add_reference_on_page(self, page_id):
        self.references_on_page.append(page_id)

    def add_reference_to_page(self, page_id):
        self.references_to_page.append(page_id)


def make_graph(dir_path):
    nodes = {}
    references = []

    for current_file in os.listdir(dir_path):
        file_path = os.path.join(dir_path, current_file)

        num = int(current_file.split('.')[0])
        node = Node(num)
        nodes[num] = node

        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()

        for line in lines:
            matches = re.findall(r"page (\d+)", line)

            for match in matches:
                references.append((num, int(match) + 22))

    for (i, j) in references:
        nodes[i].add_reference_on_page(nodes[j])
        nodes[j].add_reference_to_page(nodes[i])

    return nodes


def calculate_value(node):
    value = [0, 0, 0, 0]

    value[0] = len(node.required_word_number) * 100

    for word in node.required_word_number:
        value[1] += len(node.required_word_number[word])

    for page in node.references_to_page:
        current_sum = 0
        for word in page.required_word_number:
            current_sum += len(page.required_word_number[word])
        value[2] += current_sum

    for page in node.references_on_page:
        current_sum = 0
        for word in page.required_word_number:
            current_sum += len(page.required_word_number[word])
        value[3] += current_sum

    node.value = value[0] + value[1] * 10 + value[2] * 5 + value[3] * 3


def calculate_values(trie_tree, pages, words):
    counter = 0
    for word in words:
        current_list = trie_tree.search(word)

        if not current_list:
            counter += 1
            continue

        for current_word in current_list:
            if word in pages[current_word[0]].required_word_number:
                pages[current_word[0]].required_word_number[word].append(current_word)
            else:
                pages[current_word[0]].required_word_number[word] = [current_word]

    if counter == len(words):
        suggestions = trie_tree.suggest_alternatives(words[0])
        print(f"Da li ste mislili: {suggestions}?")
        return

    for page in pages:
        calculate_value(pages[page])


def save_graph(graph, file_path):
    for node in graph:
        graph[node].required_word_number = {}
        graph[node].value = 0

    with open(file_path, 'wb') as f:
        pickle.dump(graph, f)


def load_graph(file_path):
    with open(file_path, 'rb') as f:
        return pickle.load(f)
