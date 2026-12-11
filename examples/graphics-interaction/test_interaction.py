from fractions import Fraction as F
import unittest
from demo import Photos, Voice, barycentric, project, screen


class InteractionChecks(unittest.TestCase):
    def test_projection_matches_independent_exact_vertices(self):
        near=[(-1,-1,2),(1,-1,2),(0,1,2)]
        far=[(-2,-2,4),(2,-2,4),(0,2,4)]
        self.assertEqual(project(near),[(F(-1,2),F(-1,2)),(F(1,2),F(-1,2)),(0,F(1,2))])
        self.assertEqual(project(near),project(far))
        self.assertEqual(screen(project(near)),[(F(3,4),F(9,4)),(F(9,4),F(9,4)),(F(3,2),F(3,4))])
        with self.assertRaises(ValueError):project([(1,1,0)])

    def test_center_coverage_and_outside_counterexample(self):
        triangle=screen(project([(-1,-1,2),(1,-1,2),(0,1,2)]))
        self.assertEqual(barycentric(triangle,(F(3,2),F(3,2))),(F(1,4),F(1,4),F(1,2)))
        self.assertTrue(any(w<0 for w in barycentric(triangle,(0,0))))

    def test_stale_confirmation_changes_nothing_and_undo_is_once_only(self):
        p=Photos();p.revision=5
        self.assertFalse(p.move(4,'ABC','op9'));self.assertEqual((p.live,p.trash,p.revision),(set('ABC'),set(),5))
        self.assertTrue(p.move(5,'ABC','op9'));self.assertEqual((p.live,p.trash,p.revision),(set(),set('ABC'),6))
        self.assertTrue(p.undo('op9'));self.assertEqual((p.live,p.trash,p.revision),(set('ABC'),set(),7))
        self.assertFalse(p.undo('op9'))

    def test_cleanup_and_conflicts_prevent_blind_undo(self):
        p=Photos();p.move(4,'ABC','op9');p.trash.remove('A')
        self.assertFalse(p.undo('op9'));self.assertEqual(p.live,set())
        q=Photos();q.move(4,'ABC','op9');q.revision+=1
        self.assertFalse(q.undo('op9'))

    def test_item_relative_truncation_and_late_response_rejection(self):
        v=Voice();self.assertFalse(v.audio('R0','A1',1600));self.assertFalse(v.audio('R1','other',1600))
        self.assertTrue(v.audio('R1','A1',1600));r=v.interrupt(2260)
        self.assertEqual(r,dict(cancel_response='R1',stop_playback=True,truncate_item='A1',audio_end_ms=660))
        self.assertFalse(v.audio('R1','A1',2300));self.assertEqual(v.accepted,[1600])


if __name__=='__main__':unittest.main()
