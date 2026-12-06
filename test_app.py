import unittest
from app import advance, PACKS, view

class CoachingTest(unittest.TestCase):
    def test_role_bound_workflow(self):
        case = dict(pack=next(iter(PACKS)), baseline=None, revision=None, scores=None)
        for role, action, data in [
            ('learner', 'revise', {'answer': 'Too early'}),
            ('coach', 'baseline', {'answer': 'Wrong role'}),
        ]:
            with self.assertRaises(ValueError):
                advance(case, role, action, data)
        self.assertNotIn('prompt', view(case, 'learner'))
        case.update(advance(case, 'learner', 'baseline', {'answer': 'Roll out today.'}))
        self.assertIn('prompt', view(case, 'learner'))
        with self.assertRaises(ValueError):
            advance(case, 'learner', 'baseline', {'answer': 'Overwrite'})
        case.update(advance(case, 'learner', 'revise', {'answer': 'Pilot first.'}))
        case.update(advance(case, 'coach', 'rate', {'before': '0', 'after': '2'}))
        self.assertEqual(case['scores'], [0, 2])
        self.assertEqual(case['baseline'], 'Roll out today.')

if __name__ == '__main__':
    unittest.main()
