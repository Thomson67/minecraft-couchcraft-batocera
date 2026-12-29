"""Confirmation séparée pour changer l'apparence publique du profil Minecraft Java."""
import threading

import comptes


def model(src):
    """Même choix initial que pour l'aperçu du vestiaire, modifiable avant l'envoi."""
    if src.get_height() == 64 and src.get_has_alpha():
        offset = 20 * src.get_rowstride() + 54 * 4
        raw = src.get_pixels()
        if raw[offset + 3] < 128 and raw[offset + 7] < 128:
            return "slim"
    return "classic"


def pixels(src):
    """Réencoder uniquement les pixels de l'aperçu, sans les métadonnées du PNG importé."""
    from gi.repository import GdkPixbuf, GLib
    if not src or src.get_width() != 64 or src.get_height() not in (32, 64):
        raise ValueError
    try:
        clean = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, src.get_has_alpha(), 8, 64, src.get_height())
        src.copy_area(0, 0, 64, src.get_height(), clean, 0, 0)
        ok, png = clean.save_to_bufferv("png", [], [])
    except GLib.Error:
        raise ValueError from None
    if not ok or not png:
        raise ValueError
    return bytes(png)


MESSAGES = {
    "skin_invalid": "PNG indisponible ou invalide. Choisis un autre skin.",
    "skin_account": "Le profil actif a changé. Rouvre le vestiaire pour vérifier ton compte.",
    "skin_rejected": "Minecraft a refusé le skin. Vérifie le fichier et les autorisations du compte.",
    "skin_busy": "Trop de changements de skin. Attends avant de réessayer.",
    "skin_unknown": "Envoi non confirmé. Vérifie ton profil sur minecraft.net avant de réessayer.",
    "success": "Skin du profil Java modifié. Les serveurs peuvent mettre un moment à l’afficher.",
}


class Review:
    """Un aperçu figé et au plus un envoi par confirmation. Aucune écriture locale."""
    def __init__(self, identity, skin, src):
        self.identity, self.skin, self.src = identity, skin, src
        self.send_selected = False
        self.png = None
        self.variant = "classic"
        self.state = "confirm"
        self.status = None
        if not identity:
            self.state = "skin_account"
            return
        try:
            self.png = pixels(src)
            self.variant = model(src)
        except ValueError:
            self.state = "skin_invalid"

    def command(self, key):
        if self.state == "sending":
            return
        if key == "exit":
            return "exit"
        if key in ("back", "cancel_upload"):
            return "close"
        if self.state != "confirm":
            if key == "activate":
                return "close"
            return
        if key in ("left", "right", "change_arms") and self.src.get_height() == 64:
            self.variant = "slim" if self.variant == "classic" else "classic"
            self.send_selected = False
        elif key in ("up", "down"):
            self.send_selected = not self.send_selected
        elif key == "activate" and not self.send_selected:
            return "close"
        elif key in ("activate", "send_upload"):
            self.state = "sending"
            return "send"

    def start(self, accounts, idle_add, done):
        if self.state != "sending" or not self.png:
            return
        # Consommer cette confirmation immédiatement, même si la réponse se perd.
        png, self.png = self.png, None
        identity, variant = self.identity, self.variant

        def run():
            try:
                accounts.upload_skin(identity, png, variant, threading.Event())
            except comptes.auth.AuthError as error:
                idle_add(done, self, error.code, error.status)
            except Exception:
                idle_add(done, self, "skin_unknown", None)
            else:
                idle_add(done, self, "success", None)

        threading.Thread(target=run, daemon=True).start()


class Confirmation:
    def __init__(self, box, label, button, pads, t, unit):
        self.t = t
        self.widget = page = box(True, unit // 2)
        page.pack_start(label("Profil Java", "title"), False, False, 0)
        self.name = label("", "accent", True)
        page.pack_start(self.name, False, False, 0)
        self.notice = label("", "warning", True)
        page.pack_start(self.notice, True, True, 0)
        self.detail = label("", "muted", True)
        page.pack_start(self.detail, False, False, 0)
        self.arms = button("", "change_arms", "row")
        page.pack_start(self.arms, False, False, 0)
        self.cancel = button("Annuler", "cancel_upload", "row")
        self.send = button("Envoyer", "send_upload", "row")
        for child in (self.cancel, self.send):
            page.pack_start(child, False, False, 0)
        self.close = pads.button("A", t("Retour"), "activate", "primary", "Enter")
        page.pack_start(self.close, False, False, 0)

    def show(self, review, name):
        t = self.t
        confirming = review.state == "confirm"
        self.name.set_text("Microsoft · " + name)
        self.arms.set_visible(confirming)
        self.cancel.set_visible(confirming)
        self.send.set_visible(confirming)
        self.close.set_visible(not confirming and review.state != "sending")
        detail = ""
        if confirming:
            text = t("Envoyer ce skin à Minecraft ? Il remplacera ton skin Java sur tous tes appareils et sera visible en ligne.")
            detail = t("Ce changement ne sauvegarde pas tes choix locaux. Garde une copie de ton ancien skin.")
            self.arms.set_sensitive(review.src.get_height() == 64)
            self.arms.set_label(t("Bras fins" if review.variant == "slim" else "Bras classiques"))
            for button, selected in ((self.cancel, not review.send_selected), (self.send, review.send_selected)):
                style = button.get_style_context()
                (style.add_class if selected else style.remove_class)("selected")
        elif review.state == "sending":
            text = t("Envoi du skin à Minecraft…")
        else:
            text = (t(MESSAGES[review.state]) if review.state in MESSAGES
                    else comptes.message(t, review.state))
            if review.status:
                text += f"  (HTTP {review.status})"
            if review.state == "success":
                detail = t("Pour afficher le skin officiel ici, choisis Skin du compte puis Appliquer en local.")
        self.notice.set_text(text)
        self.detail.set_visible(bool(detail))
        self.detail.set_text(detail)
