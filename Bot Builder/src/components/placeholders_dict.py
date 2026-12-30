from ..core.deps import *

class _Bot_Ui_render_placeholders_dict_43Mixin:
    def _render_placeholders_dict(self, text, user_dict, bot=None, incoming_text=""):
        u = user_dict if isinstance(user_dict, dict) else {}
        uid = str(u.get("id", "") or "")
        fname = str(u.get("first_name", "") or "")
        lname = str(u.get("last_name", "") or "")
        full_name = f"{fname} {lname}".strip() or uid
        uname = str(u.get("username", "") or "")
        out = str(text or "")
        out = out.replace("{id}", uid)
        out = out.replace("{name}", full_name)
        out = out.replace("{username}", f"@{uname}" if uname else full_name)
        out = out.replace("{text}", str(incoming_text or ""))
        if "{date}" in out or "{time}" in out:
            now_dt = datetime.now()
            out = out.replace("{date}", now_dt.strftime("%d.%m.%Y"))
            out = out.replace("{time}", now_dt.strftime("%H:%M:%S"))
        if bot and uid:
            u_rec = ((bot.get("users") or {}).get(uid)) or {}
            _u_states = [str(x) for x in (u_rec.get("states") or [])]
            out = out.replace("{states}", ", ".join(_u_states))
            if "{state." in out:
                out = re.sub(r"\{state\.([^}]+)\}", lambda m, _st=_u_states: "True" if m.group(1) in _st else "False", out)
            if "{var." in out:
                out = re.sub(r"\{var\.([^}]+)\}", lambda m: self._get_user_var(u_rec, m.group(1)), out)
            if "{data." in out:
                udata = u_rec.get("data") or {}
                out = re.sub(r"\{data\.([^}]+)\}", lambda m: str(udata.get(m.group(1)) or ""), out)
        return out
