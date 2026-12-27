"""Annuaire HTTPS, tests sans contacter VoxLink."""
from io import BytesIO
import json
import unittest
from unittest.mock import patch

import voxlink


class Response(BytesIO):
    status = 200


def page(rooms, total=None):
    data = {"size": len(rooms), "total": len(rooms) if total is None else total, "rooms": rooms}
    return Response(json.dumps({"success": True, "data": data}).encode())


class Directory(unittest.TestCase):
    def setUp(self):
        self.client = voxlink.Client()
        opener = patch("voxlink.build_opener")
        self.request = opener.start().return_value.open
        self.addCleanup(opener.stop)

    def test_public_fabric_metadata_and_pagination(self):
        self.request.side_effect = [
            page([{"code": "ABC234", "clientType": "fabric"}, {"code": "ABC235", "visible": False}], 4),
            page([{"code": "ABC236", "hasPassword": True}, {"code": "ABC237"}], 4)]
        self.assertEqual([row["code"] for row in self.client.lobby()], ["ABC234", "ABC237"])
        for index, call in enumerate(self.request.call_args_list, 1):
            req = call.args[0]
            self.assertEqual(req.full_url, f"https://link.voxdev.top/?route=/room/list&page={index}&size=100&clientType=mod&loader=fabric")
            self.assertEqual(req.get_method(), "GET")
            self.assertEqual(req.get_header("Cache-control"), "no-cache")
            self.assertIsNone(req.data)
            self.assertLessEqual(call.kwargs["timeout"], 10)

    def test_server_caps_pages_without_reporting_effective_size(self):
        first = {"success": True, "data": {"total": 2, "rooms": [{"code": "ABC234", "visible": False}]}}
        self.request.side_effect = [Response(json.dumps(first).encode()), page([{"code": "ABC235"}], 2)]
        self.assertEqual(self.client.lobby(), [{"code": "ABC235"}])
        self.assertEqual(self.request.call_count, 2)

    def test_bounded_and_untrusted_results(self):
        self.request.side_effect = lambda *a, **kw: page([None, {}, {"code": []}, {"code": "ABC234"}], 999999)
        self.assertEqual(self.client.lobby(), [{"code": "ABC234"}])
        self.assertEqual(self.request.call_count, 5)

    def test_bad_reply_never_in_error(self):
        bad = Response(b"secret")
        bad.status = 302
        self.request.side_effect = [bad, Response(b"x" * (voxlink.MAX_BYTES + 1)), TimeoutError("secret"),
                                    Response(b'{"success":true,"data":{"rooms":42}}'), Response(b"secret"),
                                    Response(b'{"success":false,"error":"secret"}')]
        for _ in range(6):
            with self.assertRaises(voxlink.DirectoryError) as error:
                self.client.lobby()
            self.assertNotIn("secret", str(error.exception))
        with self.assertRaises(voxlink.DirectoryError):
            voxlink._RefuseRedirect().redirect_request()

    def test_cancel_before_or_during_request(self):
        def cancel(*args, **kwargs):
            self.client.cancel()
            return page([{"code": "ABC234"}])
        self.request.side_effect = cancel
        for _ in range(2):
            with self.assertRaises(voxlink.DirectoryError):
                self.client.lobby()
        self.assertEqual(self.request.call_count, 1)
