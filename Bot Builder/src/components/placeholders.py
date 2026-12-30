from ..core.deps import *

class _Bot_Ui_render_placeholders_17Mixin:
    def _render_placeholders(self, text, user):
        uid = str(getattr(user, "id", "") or "")
        fname = str(getattr(user, "first_name", "") or "")
        lname = str(getattr(user, "last_name", "") or "")
        full_name = f"{fname} {lname}".strip() or uid
        uname = str(getattr(user, "username", "") or "")
        out = str(text or "")
        out = out.replace("{id}", uid)
        out = out.replace("{name}", full_name)
        out = out.replace("{username}", f"@{uname}" if uname else full_name)
        return out
