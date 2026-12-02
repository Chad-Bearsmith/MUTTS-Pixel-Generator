"""Regression cases for Unity's visible item names."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_catalog_v136 import item_sort_key


class ItemOrder(unittest.TestCase):
    def test_numbers_and_display_names(self):
        items = ['Hair10', 'Drakosha', 'Сrossbow', 'Hair2', 'Duda', 'BlueShield']
        self.assertEqual(sorted(items, key=item_sort_key),
                         ['BlueShield', 'Сrossbow', 'Drakosha', 'Duda', 'Hair2', 'Hair10'])

    def test_hidden_tags_and_case(self):
        self.assertEqual(item_sort_key('ChiefHat [ShowEars]'), item_sort_key('chief hat'))
        self.assertEqual(item_sort_key('SamStuff[H]'), item_sort_key('Sam Stuff'))


if __name__ == '__main__':
    unittest.main()
