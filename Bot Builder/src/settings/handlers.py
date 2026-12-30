from ..core.deps import *

class _Bot_Settings_handlers_3Mixin:
    def create_handlers_submenu(self, bot_id, h_type):
        self._current_bot_id = bot_id
        self._current_h_type = h_type
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        handlers = (bot.get("handlers") or {}).get(h_type, [])
        create_keys = {
            "commands": "create_command",
            "texts": "create_text",
            "callbacks": "create_callback",
            "links": "create_link",
        }
        create_label = self._t(create_keys.get(h_type, "create_command"))
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not handlers:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('nothing_here'), create_label, lambda b=bot_id, ht=h_type: self._create_new_handler(b, ht)
                )))
            return items
        items.append(Text(
            text=create_label,
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, ht=h_type: self._create_new_handler(b, ht)
        ))
        items.append(Divider())
        h_label_map = {
            "commands": ("h_cmd_n", "edit_cmd_n", "del_cmd_n"),
            "texts": ("h_txt_n", "edit_txt_n", "del_txt_n"),
            "callbacks": ("h_cb_n", "edit_cb_n", "del_cb_n"),
            "links": ("h_lnk_n", "edit_lnk_n", "del_lnk_n"),
        }
        k_hdr, k_edit, k_del = h_label_map.get(h_type, ("h_cmd_n", "edit_cmd_n", "del_cmd_n"))
        def _trunc10(s):
            s = str(s or "").replace("\n", " ").strip()
            if not s:
                return ""
            return (s[:10] + "...") if len(s) > 10 else s
        b_uname = str(bot.get("username") or "").lstrip("@").strip()
        for idx, h in enumerate(handlers):
            hid = h.get("id")
            raw_trig = str(h.get("trigger") or "").strip()
            trig = raw_trig
            if h_type == "commands" and trig and not trig.startswith("/"):
                trig = "/" + trig
            t_trig = _trunc10(trig)
            t_text = _trunc10(h.get("text") or "")
            hdr_parts = [self._t(k_hdr, n=idx + 1)]
            if t_trig:
                hdr_parts.append(t_trig)
            if t_text:
                hdr_parts.append(t_text)
            items.append(Header(text=" — ".join(hdr_parts)))
            items.append(Text(
                text=self._t(k_edit, n=idx + 1),
                icon='msg_edit',
                create_sub_fragment=lambda b=bot_id, ht=h_type, hi=hid: self.create_handler_edit_submenu(b, ht, hi)
            ))
            if h_type == "links" and b_uname and raw_trig:
                full_link = f"https://t.me/{b_uname}?start={raw_trig}"
                items.append(Text(
                    text=self._t('copy_link_n', n=idx + 1),
                    icon='msg_copy',
                    accent=True,
                    on_click=lambda c, lnk=full_link: (copy_to_clipboard(lnk), BulletinHelper.show_copied_to_clipboard(self._t('link_copied')))
                ))
            items.append(Text(
                text=self._t(k_del, n=idx + 1),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, ht=h_type, hi=hid, n=idx+1: self._confirm_delete_handler(b, ht, hi, n)
            ))
            if idx < len(handlers) - 1:
                items.append(Divider())
        return items
