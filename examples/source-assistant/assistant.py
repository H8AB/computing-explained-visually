"""Tiny trained routing + authorized lexical retrieval + quoted answers.

Python 3.9+, standard library, synthetic bilingual data, no network or LLM.
The principal is supplied by the caller for teaching; this is not authentication.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass
import argparse
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STOP = set("a an the i may can how do to is it what when for of be my we our with will tomorrow policy".split())


def tokens(text):
    """English words + overlapping Chinese bigrams; no translation model."""
    english = [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP]
    chinese = []
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        chinese.extend(run[i:i + 2] for i in range(len(run) - 1))
    return set(english + chinese)


def cosine(a, b):
    denominator = math.sqrt(sum(x*x for x in a.values()) * sum(x*x for x in b.values()))
    return sum(value * b.get(key, 0) for key, value in a.items()) / denominator if denominator else 0.0


class TopicRouter:
    """Nearest centroid learned only from the separate labeled training fixture."""
    def __init__(self, training):
        sums, counts = defaultdict(Counter), Counter()
        for example in training:
            sums[example['topic']].update(tokens(example['text']))
            counts[example['topic']] += 1
        self.centroids = {
            topic: {term: count / counts[topic] for term, count in vector.items()}
            for topic, vector in sums.items()
        }

    def predict(self, question):
        query = Counter(tokens(question))
        scores = sorted(((cosine(query, vector), topic) for topic, vector in self.centroids.items()), reverse=True)
        # This teaching threshold is fixed before evaluating the held-out fixture.
        return scores[0][1] if scores and scores[0][0] >= 0.10 else None


@dataclass
class Result:
    topic: str
    answer: str
    citation: str
    candidates: list


class Assistant:
    def __init__(self, store, training):
        self.store = deepcopy(store)
        self.router = TopicRouter(training)

    def search(self, question, principal, language, topic=None):
        if language not in ('en', 'zh') or principal not in ('public', 'staff'):
            raise ValueError('Unknown teaching language or principal')
        query = tokens(question)
        ranked = []
        for document in self.store['documents']:
            # Enforce independently of classifier output, BEFORE scoring or quoting.
            if document['deleted']:
                continue
            if document['revision'] != self.store['current_revision'].get(document['family']):
                continue
            if not ('public' in document['audiences'] or principal in document['audiences']):
                continue
            if topic is not None and document['topic'] != topic:
                continue
            terms = tokens(document[language]['retrieval_text'])
            overlap = len(query & terms)
            # Two matching terms reduce accidental one-word matches; not semantic proof.
            if overlap >= 2:
                score = overlap / math.sqrt(max(1, len(query)) * max(1, len(terms)))
                ranked.append((score, document['id'], document))
        return [d for _, _, d in sorted(ranked, key=lambda row: (-row[0], row[1]))]

    def answer(self, question, principal='public', language='en'):
        topic = self.router.predict(question)
        found = self.search(question, principal, language, topic) if topic else []
        if not found:
            refusal = 'No supported answer.' if language == 'en' else '没有找到可支持回答的资料。'
            return Result(topic or 'unknown', refusal, '', [])
        chosen = found[0]
        return Result(topic, chosen[language]['quote'], chosen['id'], [d['id'] for d in found])


def load_demo():
    return Assistant(json.loads((HERE/'documents.json').read_text()),
                     json.loads((HERE/'training.json').read_text()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--language', choices=['en', 'zh'], default='en')
    parser.add_argument('--evaluate', action='store_true')
    args = parser.parse_args()
    assistant = load_demo()
    if args.evaluate:
        cases = json.loads((HERE/'heldout.json').read_text())
        selected = [case for case in cases if case['language'] == args.language]
        passed = 0
        for case in selected:
            result = assistant.answer(case['question'], case['principal'], case['language'])
            ok = result.citation == case['expected_citation'] and result.answer == case['expected_answer']
            passed += int(ok)
            print(f"{case['id']}: {'PASS' if ok else 'FAIL'} | {result.citation or 'REFUSE'}")
        print(f'{passed}/{len(selected)} fixed synthetic cases passed; not a general accuracy estimate.')
        return
    question = 'May I share a team photo?' if args.language == 'en' else '我可以分享团队照片吗？'
    result = assistant.answer(question, language=args.language)
    print(f'Question: {question}')
    print(f'Route: {result.topic} (not authorization)')
    print(f'Answer: {result.answer} [{result.citation}]')
    print('Method: trained topic routing + filtered lexical retrieval + exact quotation; no LLM.')


if __name__ == '__main__':
    main()
