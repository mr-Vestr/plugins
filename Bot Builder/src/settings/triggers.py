from ..core.deps import *

class _Bot_Settings_triggers_5Mixin:
    def create_triggers_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        hs = bot.get("handlers") or {}
        all_trigs = []
        for h_type in ("commands", "texts", "callbacks", "links"):
            for h in (hs.get(h_type) or []):
                all_trigs.append((h_type, h))
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not all_trigs:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_triggers'), self._t('create_trigger'),
                    lambda b=bot_id: self._pick_create_trigger_dialog(b)
                )))
            return items
        items.append(Text(
            text=self._t('create_trigger'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._pick_create_trigger_dialog(b)
        ))
        items.append(Divider())
        msg_map = {str(m.get("id")): m for m in (bot.get("messages") or [])}
        b_uname = str(bot.get("username") or "").lstrip("@").strip()
        for idx, (h_type, h) in enumerate(all_trigs):
            hid = h.get("id")
            raw_trig = str(h.get("trigger") or "").strip()
            disp_trig = f"/{raw_trig}" if (h_type == "commands" and raw_trig and not raw_trig.startswith("/")) else raw_trig
            badge = self._t(f"trig_badge_{h_type}")
            mid = str(h.get("message_id") or "")
            m_obj = msg_map.get(mid)
            m_title = str(m_obj.get("name") or "") if m_obj else ""
            hdr = f"[{badge}] {disp_trig or '...'}"
            if m_title:
                hdr += f" → {m_title}"
            items.append(Header(text=hdr))
            items.append(Text(
                text=self._t('edit_trigger'),
                icon='msg_edit',
                create_sub_fragment=lambda b=bot_id, ht=h_type, hi=hid: self.create_trigger_edit_submenu(b, ht, hi)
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
                text=self._t('delete_trigger'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, ht=h_type, hi=hid, n=idx+1: self._confirm_delete_handler(b, ht, hi, n)
            ))
            if idx < len(all_trigs) - 1:
                items.append(Divider())
        return items
