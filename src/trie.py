import os
import pickle


class Trie(object):
    def __init__(self):
        self.child = {}

    def insert(self, word, page, row, index):
        current = self.child
        for letter in word:
            if letter not in current:
                current[letter] = {}
            current = current[letter]
        current.setdefault('#', []).append((page, row, index))

    def search(self, word):
        current = self.child
        for letter in word:
            if letter not in current:
                return []
            current = current[letter]
        return current.get('#', [])

    def starts_with(self, prefix):
        current = self.child
        for letter in prefix:
            if letter not in current:
                return False
            current = current[letter]
        return True

    def find_words_with_prefix(self, prefix):
        def collect_words(node, word):
            words = []
            for char, child_node in node.items():
                if char == '#':
                    words.append(word)
                else:
                    words.extend(collect_words(child_node, word + char))
            return words

        current = self.child
        for letter in prefix:
            if letter not in current:
                return []
            current = current[letter]

        return collect_words(current, prefix)

    def suggest_alternatives(self, word):
        all_words = self.find_words_with_prefix('')
        suggestions = sorted(all_words, key=lambda w: self.levenshtein_distance(word, w))[:3]
        return suggestions

    @staticmethod
    def levenshtein_distance(word1, word2):
        if len(word1) < len(word2):
            return Trie.levenshtein_distance(word2, word1)

        if len(word2) == 0:
            return len(word1)

        previous_row = range(len(word2) + 1)
        for i, c1 in enumerate(word1):
            current_row = [i + 1]
            for j, c2 in enumerate(word2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def search_phrase(self, phrase):
        words = phrase.split()
        if not words:
            return []

        first_word_positions = self.search(words[0])
        results = []

        for first_position in first_word_positions:
            page, start_row, start_index = first_position
            current_row, current_index = start_row, start_index

            for word in words[1:]:
                word_positions = self.search(word)
                found = False

                for pos in word_positions:
                    p, r, i = pos
                    if p == page and r == current_row and i == current_index + 1:
                        current_row, current_index = r, i
                        found = True
                        break

                if not found:
                    break
            else:
                results.append((page, start_row, start_index))

        return results


def make_trie(dir_path):
    trie = Trie()

    for current_file in os.listdir(dir_path):
        file_path = os.path.join(dir_path, current_file)
        num = int(current_file.split('.')[0])

        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()

        for row, line in enumerate(lines):
            for index, word in enumerate(line.split()):
                trie.insert(word.lower(), num, row, index)

    return trie


def save_trie(trie, file_path):
    with open(file_path, 'wb') as f:
        pickle.dump(trie, f)


def load_trie(file_path):
    with open(file_path, 'rb') as f:
        return pickle.load(f)
