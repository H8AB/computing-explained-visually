import json
from pathlib import Path
import unittest
from assistant import load_demo

HERE = Path(__file__).resolve().parent


class SourceAssistantTests(unittest.TestCase):
    def test_separate_fixed_bilingual_cases(self):
        assistant = load_demo()
        training = json.loads((HERE/'training.json').read_text())
        cases = json.loads((HERE/'heldout.json').read_text())
        self.assertFalse({c['question'] for c in cases} & {t['text'] for t in training})
        for case in cases:
            with self.subTest(case=case['id']):
                result = assistant.answer(case['question'], case['principal'], case['language'])
                self.assertEqual(result.citation, case['expected_citation'])
                self.assertEqual(result.answer, case['expected_answer'])

    def test_routing_cannot_grant_access(self):
        assistant = load_demo()
        question = 'client photos publication date'
        for topic in [None, 'photo', 'billing', 'forged-admin-topic']:
            public = assistant.search(question, 'public', 'en', topic)
            self.assertEqual(public, [])
        staff = assistant.search(question, 'staff', 'en', 'photo')
        self.assertEqual([d['id'] for d in staff], ['KB-CLIENT-v1'])

    def test_update_delete_and_permission_change_take_effect_next_request(self):
        assistant = load_demo()
        question = 'share team photo'
        old = assistant.store['documents'][0]
        newer = dict(old, id='KB-PHOTO-v3', revision=3)
        newer['en'] = dict(old['en'], quote='Keep team photos inside the team.')
        assistant.store['documents'].append(newer)
        assistant.store['current_revision']['KB-PHOTO'] = 3
        self.assertEqual(assistant.answer(question).citation, 'KB-PHOTO-v3')
        self.assertEqual(assistant.answer(question).answer, 'Keep team photos inside the team.')
        newer['audiences'] = ['staff']
        self.assertEqual(assistant.answer(question).citation, '')
        self.assertEqual(assistant.answer(question, 'staff').citation, 'KB-PHOTO-v3')
        newer['deleted'] = True
        self.assertEqual(assistant.answer(question, 'staff').citation, '')

    def test_deleted_and_old_records_never_rank(self):
        assistant = load_demo()
        found = assistant.search('share team photo consent', 'public', 'en')
        self.assertEqual([d['id'] for d in found], ['KB-PHOTO-v2'])
        self.assertEqual(assistant.search('deleted secret retention code', 'public', 'en'), [])


if __name__ == '__main__':
    unittest.main()
