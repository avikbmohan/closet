import tempfile
import unittest
from pathlib import Path

from closet.model import Entry, Inventory, State

EXAMPLE = Path(__file__).parent.parent / "examples" / "inventory.json"


class ModelTest(unittest.TestCase):
    def test_same_color_and_length_different_brand_are_counted_apart(self):
        inventory = Inventory.load(EXAMPLE)
        inventory.entries["socks-adidas-black-full"].wear()
        self.assertEqual(inventory.entries["socks-adidas-black-full"].clean, 5)
        self.assertEqual(inventory.entries["socks-under-armour-black-full"].clean, 3)

    def test_socks_go_to_laundry_and_run_out(self):
        socks = Entry("s", "socks", 1)
        self.assertEqual(socks.wear(), State.LAUNDRY)
        self.assertEqual(socks.available, 0)
        with self.assertRaises(ValueError):
            socks.wear()

    def test_jeans_have_no_wear_limit(self):
        jeans = Entry("j", "jeans", 1)
        for _ in range(50):
            self.assertEqual(jeans.wear(), State.WEAR_AGAIN)
        self.assertEqual(jeans.available, 1)
        jeans.move(State.WEAR_AGAIN, State.LAUNDRY)
        self.assertEqual(jeans.available, 0)

    def test_already_worn_piece_is_used_first(self):
        hoodies = Entry("h", "hoodie", 2, wear_again=1)
        hoodies.wear()
        self.assertEqual((hoodies.clean, hoodies.wear_again), (1, 1))

    def test_entry_can_override_its_category(self):
        self.assertEqual(Entry("t", "tee", 1, rewear=True).wear(), State.WEAR_AGAIN)
        self.assertEqual(Entry("h", "hoodie", 1, rewear=False).wear(), State.LAUNDRY)

    def test_laundry_done_leaves_wear_again_alone(self):
        inventory = Inventory([Entry("j", "jeans", 3, wear_again=1, laundry=1)])
        inventory.laundry_done()
        self.assertEqual((inventory.entries["j"].clean, inventory.entries["j"].wear_again), (2, 1))

    def test_bad_data_is_rejected(self):
        for kwargs in ({"quantity": 1, "laundry": 2}, {"quantity": -1}, {"quantity": 1.5}):
            with self.assertRaises(ValueError):
                Entry("x", "tee", **kwargs)
        with self.assertRaises(ValueError):
            Inventory([Entry("x", "tee", 1), Entry("x", "tee", 1)])

    def test_save_and_load_round_trip(self):
        inventory = Inventory.load(EXAMPLE)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data" / "inventory.json"
            inventory.save(path)
            self.assertEqual(Inventory.load(path).entries, inventory.entries)


if __name__ == "__main__":
    unittest.main()
