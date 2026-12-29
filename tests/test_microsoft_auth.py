"""Parcours Microsoft, Xbox et Minecraft simulés intégralement hors réseau."""
import base64
from dataclasses import replace
from io import BytesIO
import json
from socket import EAI_AGAIN, gaierror
from ssl import SSLCertVerificationError
from struct import pack
from unittest import TestCase
from unittest.mock import Mock, patch
from urllib.parse import parse_qs
import zlib

import microsoft_auth as auth


CLIENT = "00001111-aaaa-2222-bbbb-3333cccc4444"
DEVICE = dict(user_code="ABC123YZ5", device_code="private-device", expires_in=900, interval=5,
              verification_uri="https://www.microsoft.com/link")
OAUTH = dict(access_token="private-ms", refresh_token="private-next")
PROFILE = dict(name="Test_Xbox", id="1234567890abcdef1234567890abcdef")


def skin_png(height=64):
    def chunk(tag, data):
        return pack(">I", len(data)) + tag + data + pack(">I", zlib.crc32(tag + data))
    header = pack(">IIBBBBB", 64, height, 8, 6, 0, 0, 0)
    pixels = (b"\0" + b"\x00\xaa\x88\xff" * 64) * height
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


class Clock:
    def __init__(self):
        self.stopped, self.time, self.waits = False, 0, []

    def is_set(self):
        return self.stopped

    def wait(self, delay):
        self.waits.append(delay)
        self.time += delay
        return self.stopped


class Response(BytesIO):
    def __init__(self, value):
        self.status, body = value if isinstance(value, tuple) else (200, value)
        super().__init__(body if isinstance(body, bytes) else json.dumps(body).encode())


def success():
    return [DEVICE, OAUTH, {"Token": "private-user"},
            {"Token": "private-xsts", "DisplayClaims": {"xui": [{"uhs": "101", "xid": "123456789"}]}},
            {"access_token": "private-java"}, {"items": [{"name": "game_minecraft"}]}, PROFILE]


class Authentication(TestCase):
    def setUp(self):
        self.show = Mock()
        self.clock = Clock()
        self.traffic = []

        def connect(host, timeout):
            self.assertTrue(0 < timeout <= 20)
            connection = Mock()
            connection.request.side_effect = lambda method, path, body, headers: self.traffic.append(
                (host, method, path, body, headers))
            connection.getresponse.side_effect = self.response
            return connection

        for name, effect in (("HTTPSConnection", connect), ("monotonic", lambda: self.clock.time)):
            mock = patch.object(auth, name, side_effect=effect)
            mock.start()
            self.addCleanup(mock.stop)

    def response(self):
        value = self.replies.pop(0)
        if isinstance(value, Exception):
            raise value
        return Response(value)

    def login(self, replies, progress=None):
        self.replies = list(replies)
        return auth.login(CLIENT, self.show, self.clock, progress=progress)

    def fails(self, replies, code):
        with self.assertRaises(auth.AuthError) as caught:
            self.login(replies)
        self.assertEqual(caught.exception.code, code)
        self.assertNotIn("private", repr(caught.exception))

    def test_device_to_java_no_redirect_no_token_in_url(self):
        result = self.login(success())
        self.assertEqual(result.name, "Test_Xbox")
        self.assertEqual(result.uuid, "12345678-90ab-cdef-1234-567890abcdef")
        self.assertEqual(result.xuid, "123456789")
        self.assertEqual(result.client_id, CLIENT)
        self.assertEqual(result.token, "private-java")
        self.assertEqual(result.refresh_token, "private-next")
        self.assertNotIn("private", repr(result))
        self.assertNotIn("123456789'", repr(result))
        self.show.assert_called_once_with(DEVICE["verification_uri"], DEVICE["user_code"], 900)
        self.assertEqual(self.clock.waits, [5])
        self.assertEqual([row[:3] for row in self.traffic], [
            ("login.microsoftonline.com", "POST", "/consumers/oauth2/v2.0/devicecode"),
            ("login.microsoftonline.com", "POST", "/consumers/oauth2/v2.0/token"),
            ("user.auth.xboxlive.com", "POST", "/user/authenticate"),
            ("xsts.auth.xboxlive.com", "POST", "/xsts/authorize"),
            ("api.minecraftservices.com", "POST", "/authentication/login_with_xbox"),
            ("api.minecraftservices.com", "GET", "/entitlements/mcstore"),
            ("api.minecraftservices.com", "GET", "/minecraft/profile")])
        self.assertEqual(parse_qs(self.traffic[0][3].decode()), {
            "client_id": [CLIENT], "scope": ["XboxLive.SignIn XboxLive.offline_access"]})
        poll = parse_qs(self.traffic[1][3].decode())
        self.assertEqual(poll["device_code"], [DEVICE["device_code"]])
        self.assertEqual(poll["grant_type"], ["urn:ietf:params:oauth:grant-type:device_code"])
        self.assertEqual(json.loads(self.traffic[2][3])["Properties"]["RpsTicket"], "d=private-ms")
        self.assertEqual(json.loads(self.traffic[3][3])["Properties"]["UserTokens"], ["private-user"])
        self.assertEqual(json.loads(self.traffic[4][3])["identityToken"], "XBL3.0 x=101;private-xsts")
        for index, (_, _, path, body, headers) in enumerate(self.traffic):
            self.assertNotIn("private", path)
            self.assertNotIn("client_secret", str(body))
            if index < 5:
                self.assertNotIn("Authorization", headers)
            else:
                self.assertEqual(headers["Authorization"], "Bearer private-java")

    def test_supported_urls_and_device_code_polling(self):
        for url in auth.VERIFICATION_URIS:
            self.show.reset_mock()
            self.clock.waits.clear()
            self.login([dict(DEVICE, verification_uri=url + "/", interval=3),
                        (400, {"error": "authorization_pending"}), (400, {"error": "slow_down"}),
                        (400, {"error": "authorization_pending"}), *success()[1:]])
            self.show.assert_called_once_with(url, DEVICE["user_code"], 900)
            self.assertEqual(self.clock.waits, [3, 3, 8, 8])

    def test_progress_only_reports_fixed_steps_after_microsoft_approval(self):
        events = []
        def report(stage):
            events.append((stage, len(self.traffic)))
        self.login([DEVICE, (400, {"error": "authorization_pending"}), *success()[1:]], report)
        self.assertEqual(events, [("xbox", 3), ("xsts", 4), ("minecraft", 5),
                                  ("rights", 6), ("profile", 7)])
        events.clear()
        self.traffic.clear()
        with self.assertRaisesRegex(auth.AuthError, "denied"):
            self.login([DEVICE, (400, {"error": "authorization_declined"})], report)
        self.assertEqual(events, [])
        with self.assertRaisesRegex(auth.AuthError, "license"):
            self.login([*success()[:5], {"items": []}, {"items": []}], report)
        self.assertEqual([stage for stage, _ in events], ["xbox", "xsts", "minecraft", "rights"])

    def test_cancel_during_progress_stops_the_next_request(self):
        def report(stage):
            if stage == "xsts":
                self.clock.stopped = True
        with self.assertRaisesRegex(auth.AuthError, "cancelled"):
            self.login(success(), report)
        self.assertEqual(self.traffic[-1][2], "/user/authenticate")

    def test_temporary_sign_in_if_only_renewal_is_missing(self):
        oauth = dict(access_token="private-ms")
        result = self.login([DEVICE, oauth, *success()[2:]])
        self.assertIsNone(result.refresh_token)
        self.assertEqual(result.name, PROFILE["name"])
        self.fails([DEVICE, oauth, *success()[2:5], {"items": []}, {"items": []}], "license")
        self.fails([DEVICE, {}, *success()[2:]], "service")
        for invalid in ("", None, "invalid\nprivate"):
            self.fails([DEVICE, dict(oauth, refresh_token=invalid)], "reauth")

    def test_retry_transient_polling_errors_only_with_backoff(self):
        replies = [DEVICE, TimeoutError("private"), (400, {"error": "slow_down"}),
                   ConnectionResetError("private"), *success()[1:]]
        result = self.login(replies)
        self.assertEqual(result.name, PROFILE["name"])
        self.assertEqual(self.clock.waits, [5, 10, 15, 30])
        self.show.assert_called_once()
        self.assertEqual(len({entry[3] for entry in self.traffic[1:5]}), 1)
        self.clock.waits.clear()
        self.fails([DEVICE, gaierror(EAI_AGAIN, "private"), TimeoutError(), TimeoutError()], "network")
        self.assertEqual(self.clock.waits, [5, 10, 20])
        self.clock.waits.clear()
        self.fails([dict(DEVICE, expires_in=9), TimeoutError()], "expired")
        self.assertEqual(self.clock.waits, [5, 4])
        self.fails([DEVICE, SSLCertVerificationError("private")], "network")
        self.fails([DEVICE, TimeoutError(), (400, {"error": "access_denied"})], "denied")
        self.fails([DEVICE, OAUTH, TimeoutError()], "network")

    def test_poll_stops_on_expiry_refusal_or_cancel(self):
        self.fails([dict(DEVICE, expires_in=2)], "expired")
        self.assertEqual(self.clock.waits, [2])
        for error, code in (("authorization_declined", "denied"), ("access_denied", "denied"),
                            ("expired_token", "expired"), ("bad_verification_code", "expired"),
                            ("invalid_client", "client"), ("invalid_scope", "client")):
            self.fails([DEVICE, (400, {"error": error, "error_description": "private"})], code)
        self.traffic.clear()
        self.show.side_effect = lambda *_: setattr(self.clock, "stopped", True)
        self.fails([DEVICE], "cancelled")
        self.fails([], "cancelled")
        self.assertEqual(len(self.traffic), 1)

    def test_invalid_oauth_data_never_shown(self):
        for change in ({"verification_uri": "https://www.microsoft.com/link?leak=private"},
                       {"verification_uri": "https://microsoft.com@elsewhere.invalid/devicelogin"},
                       {"verification_uri": "http://www.microsoft.com/link"},
                       {"verification_uri": "https://www.microsoft.com.link.invalid/link"},
                       {"verification_uri": "https://example.com/"},
                       {"user_code": "a\nInjected"}, {"device_code": ""}, {"expires_in": "900"},
                       {"interval": True}, {"interval": 0}):
            self.fails([dict(DEVICE, **change)], "service")
        self.show.assert_not_called()

    def test_no_unknown_client_or_bad_refresh(self):
        for client in (None, "bad", "00000000-0000-0000-0000-000000000000"):
            with self.assertRaisesRegex(auth.AuthError, "client"):
                auth.login(client, self.show, self.clock)
        with self.assertRaisesRegex(auth.AuthError, "reauth"):
            auth.refresh(CLIENT, "value\ninjected", self.clock)
        self.assertFalse(self.traffic)
        self.replies = [(400, {"error": "invalid_grant"})]
        with self.assertRaisesRegex(auth.AuthError, "reauth"):
            auth.refresh(CLIENT, "private-old", self.clock)

    def test_renewal_rotates_when_supplied_and_rechecks_rights(self):
        for response, expected in ((OAUTH, "private-next"), (dict(access_token="private-ms"), "private-old")):
            self.replies = [response, *success()[2:]]
            self.traffic.clear()
            session = auth.refresh(CLIENT, "private-old", self.clock)
            self.assertEqual(session.refresh_token, expected)
            self.assertEqual(len(self.traffic), 6)
            data = parse_qs(self.traffic[0][3].decode())
            self.assertEqual(data["grant_type"], ["refresh_token"])
            self.assertEqual(data["refresh_token"], ["private-old"])
        self.replies = [*success()[1:5], {"items": []}, {"items": []}]
        with self.assertRaisesRegex(auth.AuthError, "license"):
            auth.refresh(CLIENT, "private-old", self.clock)

    def test_xbox_restrictions(self):
        for xerr, code in ((2148916238, "family"), ("2148916233", "xbox")):
            self.fails([*success()[:3], (401, {"XErr": xerr, "Redirect": "https://example.com"})], code)
        self.fails([*success()[:3], {"Token": "private", "DisplayClaims": {"xui": []}}], "service")

    def test_minecraft_app_registration_requires_an_explicit_response(self):
        denial = {"errorMessage": "Invalid app registration, see private"}
        for body in (denial, {"errorMessage": " invalid APP registration"}):
            self.fails([*success()[:4], (403, body)], "registration")
            self.assertEqual(self.traffic[-1][2], "/authentication/login_with_xbox")
        for body in (b"private", {}, {"errorMessage": None}, {"errorMessage": "private"}):
            self.fails([*success()[:4], (403, body)], "minecraft_denied")
        self.fails([*success()[:4], (400, denial)], "service")
        self.fails([*success()[:5], (403, denial)], "service")
        self.fails([(400, dict(denial, error="invalid_client"))], "client")
        self.replies = [*success()[1:4], (403, denial)]
        with self.assertRaisesRegex(auth.AuthError, "registration"):
            auth.refresh(CLIENT, "private-old", self.clock)

    def test_empty_purchase_list_requires_an_explicit_java_license(self):
        profile = self.login([*success()[:5], {"items": []}, {"items": [{"name": "product_minecraft"}]}, PROFILE])
        self.assertEqual(profile.name, PROFILE["name"])
        self.assertRegex(self.traffic[6][2], r"^/entitlements/license[?]requestId=[0-9a-f-]{36}$")
        self.fails([*success()[:5], {"items": []}, {"items": []}], "license")
        self.fails([*success()[:5], {"items": []}, (401, {})], "reauth")

    def test_entitlement_and_profile_are_both_required(self):
        for products in ([{"name": "game_dungeons"}], [{"name": "game_minecraft_bedrock"}]):
            profile = self.login([*success()[:5], {"items": products}, *success()[5:]])
            self.assertEqual(profile.name, PROFILE["name"])
            self.assertIn("/entitlements/license?", self.traffic[-2][2])
            self.fails([*success()[:5], {"items": products}, {"items": products}], "license")
            self.assertIn("/entitlements/license?", self.traffic[-1][2])
        for profile in ((404, {}), dict(PROFILE, id="bad"), dict(PROFILE, name="A b"), dict(PROFILE, demo=True)):
            self.fails([*success()[:6], profile], "profile")
        self.fails([*success()[:5], (401, {"message": "private"})], "reauth")
        for malformed in ({}, {"items": {}}, {"items": [{}]}, {"items": [None]}):
            self.fails([*success()[:5], malformed], "service")
            self.assertEqual(self.traffic[-1][2], "/entitlements/mcstore")

    def test_xuid_in_minecraft_metadata(self):
        replies = success()
        del replies[3]["DisplayClaims"]["xui"][0]["xid"]
        payload = base64.urlsafe_b64encode(b'{"xuid":"999"}').rstrip(b"=").decode()
        replies[4] = {"access_token": "header." + payload + ".footer"}
        self.assertEqual(self.login(replies).xuid, "999")
        replies[4] = {"access_token": "broken"}
        self.fails(replies, "xuid")
        for invalid in ("0", "0123", 2 ** 64, -1, "private"):
            replies[3]["DisplayClaims"]["xui"][0]["xid"] = invalid
            self.fails(replies, "xuid")

    def test_java_bearer_matches_the_bridge(self):
        for token in ("null", "bad=middle", "a" * 16385, "bad\r\nheader", "%bad"):
            self.fails([*success()[:4], {"access_token": token}], "service")
        for token in ("A.b_c-0~+/==", "a" * 16384):
            replies = success()
            replies[4] = {"access_token": token}
            self.assertEqual(self.login(replies).token, token)

    def test_skin_upload_only_sends_game_token_variant_and_png(self):
        session = self.login(success())
        for height, variant in ((64, "classic"), (64, "slim"), (32, "classic")):
            self.traffic.clear()
            png = skin_png(height)
            self.replies = [dict(PROFILE, skins=[dict(state="ACTIVE", variant=variant.upper())])]
            self.assertIsNone(auth.upload_skin(session, png, variant, self.clock))
            (host, method, path, body, headers), = self.traffic
            self.assertEqual((host, method, path), ("api.minecraftservices.com", "POST", "/minecraft/profile/skins"))
            self.assertEqual(headers["Authorization"], "Bearer private-java")
            self.assertNotIn(session.refresh_token, str(headers))
            self.assertNotIn(b"private", body)
            content_type, boundary = headers["Content-Type"].split("; boundary=")
            self.assertEqual(content_type, "multipart/form-data")
            self.assertEqual(body.split(b"--" + boundary.encode()), [
                b"", b'\r\nContent-Disposition: form-data; name="variant"\r\n\r\n' + variant.encode() + b"\r\n",
                b'\r\nContent-Disposition: form-data; name="file"; filename="skin.png"\r\n'
                b'Content-Type: image/png\r\n\r\n' + png + b"\r\n", b"--\r\n"])

    def test_invalid_or_cancelled_skin_never_sent(self):
        session = self.login(success())
        self.traffic.clear()
        png = skin_png()
        for source, variant in ((b"x", "classic"), (png, "slim\r\nprivate"), (png, "other"),
                                (skin_png(32), "slim"), (skin_png(63), "classic"),
                                (png[:-1], "classic"), (png * 16384, "classic")):
            with self.assertRaisesRegex(auth.AuthError, "^skin_invalid$"):
                auth.upload_skin(session, source, variant, self.clock)
        for invalid in (None, replace(session, uuid="invalid"), replace(session, token="null"),
                        replace(session, token="private\r\n"), replace(session, name="bad name")):
            with self.assertRaisesRegex(auth.AuthError, "^reauth$"):
                auth.upload_skin(invalid, png, "classic", self.clock)
        self.clock.stopped = True
        with self.assertRaisesRegex(auth.AuthError, "^cancelled$"):
            auth.upload_skin(session, png, "classic", self.clock)
        self.assertFalse(self.traffic)

    def test_skin_rejections_or_uncertain_result_never_retry_or_disclose_response(self):
        session = self.login(success())
        valid = dict(PROFILE, skins=[dict(state="ACTIVE", variant="CLASSIC")])
        for reply, code, http in (
                ((401, {}), "reauth", 401), ((403, b"private"), "skin_rejected", 403),
                ((400, {"errorMessage": "private"}), "skin_rejected", 400),
                ((408, {}), "skin_unknown", 408),
                ((429, b"private"), "skin_busy", 429), ((503, {}), "skin_unknown", 503),
                ((302, {}), "skin_unknown", None), (TimeoutError("private"), "skin_unknown", None),
                (ConnectionResetError("private"), "skin_unknown", None),
                (b"private", "skin_unknown", None), ((204, b""), "skin_unknown", None),
                (dict(valid, id="f" * 32), "skin_unknown", None),
                (dict(valid, name="OtherPlayer"), "skin_unknown", None),
                (dict(valid, error="private"), "skin_unknown", None),
                (dict(valid, skins=[dict(state="ACTIVE", variant="SLIM")]), "skin_unknown", None),
                (dict(valid, skins=[]), "skin_unknown", None)):
            with self.subTest(code=code, http=http):
                self.traffic.clear()
                self.replies = [reply]
                with self.assertRaises(auth.AuthError) as caught:
                    auth.upload_skin(session, skin_png(), "classic", self.clock)
                self.assertEqual(len(self.traffic), 1)
                error = caught.exception
                self.assertEqual((error.code, error.status, error.retryable), (code, http, False))
                self.assertNotIn("private", repr(vars(error)))

    def test_skin_cancel_after_post_does_not_claim_to_undo_the_change(self):
        session = self.login(success())
        self.traffic.clear()
        def late_cancel():
            self.clock.stopped = True
            return Response(dict(PROFILE, skins=[dict(state="ACTIVE", variant="CLASSIC")]))
        self.response = late_cancel
        self.assertIsNone(auth.upload_skin(session, skin_png(), "classic", self.clock))
        self.assertEqual(len(self.traffic), 1)

    def test_invalid_or_too_large_response_and_timeouts(self):
        for reply in ((302, {}), (503, {}), (429, {}), b"private", [], b"x" * (auth._MAX_RESPONSE + 1)):
            self.fails([reply], "service")
        self.fails([TimeoutError("private")], "network")
        self.assertEqual(len(self.traffic), 7)

    def test_only_http_error_status_is_preserved(self):
        for value in (None, True, 200, 302, 399, 600, 401.0, "403 private", {"private": 401}):
            self.assertIsNone(auth.AuthError("service", value).status)
        for position, status, extra in (
                (0, 400, {"error": "invalid_client"}), (1, 400, {"error": "access_denied"}),
                (2, 401, {}), (3, 401, {"XErr": "2148916238"}),
                (4, 403, {"errorMessage": "Invalid app registration, private"}),
                (5, 401, {}), (5, 403, {}), (6, 404, {}), (6, 429, {}), (6, 503, {})):
            with self.subTest(position=position, status=status):
                with self.assertRaises(auth.AuthError) as caught:
                    self.login([*success()[:position], (status, dict(extra, message="private"))])
                error = caught.exception
                self.assertEqual(error.status, status)
                self.assertEqual(str(error), error.code)
                self.assertNotIn("private", repr(vars(error)))
        self.replies = [(400, {"error": "invalid_grant"})]
        with self.assertRaises(auth.AuthError) as caught:
            auth.refresh(CLIENT, "private-old", self.clock)
        self.assertEqual(caught.exception.status, 400)
