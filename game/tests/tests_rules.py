# game/tests/test_rules.py

from django.test import TestCase
from game.models import PlayerState, PuzzleState
from storyproject.game.rules1 import handle_action


class TestRoom1Rules(TestCase):
    def setUp(self):
        self.player = PlayerState.objects.create()
        self.puzzle = PuzzleState.objects.create(player=self.player)

    def test_wardrobe_first_inspect(self):
        result = handle_action(
            self.player,
            self.puzzle,
            "조사 장롱"
        )

        self.puzzle.refresh_from_db()

        self.assertTrue(self.puzzle.wardrobe_checked)
        self.assertTrue(self.puzzle.paper_found)
        self.assertEqual(
            result["message_key"],
            "WARDROBE_FIRST_INSPECT"
        )
