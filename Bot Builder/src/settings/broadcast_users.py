from ..core.deps import *

class _Bot_Settings_broadcast_users_19Mixin:
    def create_broadcast_users_submenu(self, bot_id, bc_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        bc = next((x for x in (bot.get("broadcasts") or []) if str(x.get("id")) == str(bc_id)), None)
        if not bc:
            return [Text(text=self._t('nothing_here'))]
        t_ids = [str(x) for x in (bc.get("target_ids") or []) if str(x).strip()]
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not t_ids:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('broadcast_no_selected_users'), self._t('broadcast_add_user'),
                    lambda b=bot_id, bid=bc_id: self._open_add_broadcast_user_sheet(b, bid)
                )))
            return items
        items.append(Text(
            text=self._t('broadcast_add_user'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, bid=bc_id: self._open_add_broadcast_user_sheet(b, bid)
        ))
        items.append(Text(
            text=self._t('broadcast_clear_list'),
            icon='msg_delete',
            red=True,
            on_click=lambda c, b=bot_id, bid=bc_id: self._update_broadcast_field(b, bid, "target_ids", [], reload_ui=True)
        ))
        items.append(Divider())
        users = bot.get("users") or {}
        for uid_s in t_ids:
            u_obj = users.get(uid_s)
            if u_obj is None:
                u_obj = next((uv for uv in users.values() if str(uv.get("id")) == uid_s), None)
            if u_obj is not None:
                u_name = str(u_obj.get("name") or uid_s)
                u_un = str(u_obj.get("username") or "")
                label = f"{u_name} (@{u_un}) — {uid_s}" if u_un else f"{u_name} — {uid_s}"
            else:
                label = f"ID: {uid_s}"
            items.append(Text(
                text=label,
                icon='msg_contacts',
                on_click=lambda c, b=bot_id, bid=bc_id, u_id=uid_s: self._confirm_remove_broadcast_user(b, bid, u_id)
            ))
        return items
