import unittest

from services.table_message import game_startapp, table_caption


class Player:
    def __init__(self, name):
        self.full_name = name
        self.mention = name
        self.user_id = 1


class Game:
    def __init__(self, **kwargs):
        self.status = "lobby"
        self.white_joined = False
        self.black_joined = False
        self.white_player = Player("Ali")
        self.black_player = Player("Vali")
        self.winner = None
        self.id = 7
        for key, value in kwargs.items():
            setattr(self, key, value)


class TableTextTest(unittest.TestCase):
    def test_waiting_copy_stays_short(self):
        self.assertEqual(table_caption("checkers", Game()), "Shashka\nIkkalasini kutyapmiz.")
        one = Game(white_joined=True)
        self.assertEqual(table_caption("checkers", one), "Shashka\nAli kirdi.\nIkkinchisini kutyapmiz.")
        started = Game(status="active", white_joined=True, black_joined=True)
        self.assertEqual(table_caption("chess", started), "Shaxmat\nO'yin boshlandi.")

    def test_startapp_payload(self):
        self.assertEqual(game_startapp("checkers", 12), "c12")
        self.assertEqual(game_startapp("chess", 4), "h4")


if __name__ == "__main__":
    unittest.main()
