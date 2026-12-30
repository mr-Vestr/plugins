from ..core.deps import *

class _Bot_Settings_messages_7Mixin:
    def create_messages_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        msgs = bot.get("messages") or []
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not msgs:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_messages'), self._t('create_message'),
                    lambda b=bot_id: self._create_new_message(b)
                )))
            return items
        items.append(Text(
            text=self._t('create_message'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._create_new_message(b)
        ))
        items.append(Divider())
        for idx, m in enumerate(msgs):
            mid = m.get("id")
            mname = str(m.get("name") or self._t('default_message_name', n=idx + 1))
            prev = str(m.get("text") or "").replace("\n", " ").strip()
            if len(prev) > 20:
                prev = prev[:20] + "..."
            hdr = f"{mname} — {prev}" if prev else mname
            items.append(Header(text=hdr))
            items.append(Text(
                text=self._t('edit_message'),
                icon='msg_edit',
                create_sub_fragment=lambda b=bot_id, m_id=mid: self.create_message_edit_submenu(b, m_id)
            ))
            items.append(Text(
                text=self._t('delete_message'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, m_id=mid, nm=mname: self._confirm_delete_message(b, m_id, nm)
            ))
            if idx < len(msgs) - 1:
                items.append(Divider())
        return items
