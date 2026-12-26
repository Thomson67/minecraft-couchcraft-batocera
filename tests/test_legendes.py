"""Icônes de manette, sans lancer GTK ni modifier les commandes du jeu."""
import unittest
import xml.etree.ElementTree as ET
from types import SimpleNamespace
from unittest.mock import Mock, call

import legendes


class PadLegends(unittest.TestCase):
    def test_device_names_and_default(self):
        for name in ("Dual Shock 4", "Dual-Sense Edge", "Sony Interactive Entertainment Wireless Controller",
                     "PLAYSTATION(R)3 Controller", "PS4 Controller", "DS4"):
            with self.subTest(name=name):
                self.assertTrue(legendes.sony(SimpleNamespace(name=name)))
        for name in ("Xbox Wireless Controller", "8BitDo Ultimate", "Wireless Controller", None):
            with self.subTest(name=name):
                self.assertFalse(legendes.sony(SimpleNamespace(name=name)))
        self.assertFalse(legendes.sony(None))
        self.assertFalse(legendes.sony(SimpleNamespace(name="PS4", info=SimpleNamespace(vendor=0x045e))))

    def test_every_button_has_a_font_independent_icon(self):
        for key in legendes.LABELS:
            with self.subTest(key=key):
                xbox, ps = (legendes.svg(key, family) for family in (False, True))
                for data in (xbox, ps):
                    image = ET.fromstring(data)
                    self.assertEqual(image.attrib["viewBox"], "0 0 32 32")
                    self.assertTrue(all(node.tag.split("}")[-1] in ("svg", "path", "g", "circle")
                                        for node in image.iter()))
                if key in legendes.PS:
                    self.assertNotEqual(xbox, ps)
        for code, xbox in zip(("L1", "R1", "L2", "R2", "L3", "R3"), ("LB", "RB", "LT", "RT", "LS", "RS")):
            self.assertEqual(legendes.label(code, False), xbox)
            self.assertEqual(legendes.label(code, True), code)

    def test_change_only_redraws_when_family_changes(self):
        pads = legendes.Legends(None, None, None, 16, Mock())
        first, second = Mock(code="A"), Mock(code="R1")
        pads.icons.update((first, second))
        pads._draw = Mock()
        pads.controller(SimpleNamespace(name="DualSense"))
        pads.controller(SimpleNamespace(name="DualShock"))
        self.assertTrue(pads.playstation)
        pads._draw.assert_has_calls([call(first, "A"), call(second, "R1")], any_order=True)
        self.assertEqual(pads._draw.call_count, 2)
        pads.icons.discard(first)
        pads._draw.reset_mock()
        pads.controller(None)
        self.assertFalse(pads.playstation)
        pads._draw.assert_called_once_with(second, "R1")
        pads.dispatch.assert_not_called()
