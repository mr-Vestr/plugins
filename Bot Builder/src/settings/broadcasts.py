from ..core.deps import *

class _Bot_Settings_broadcasts_17Mixin:
    def create_broadcasts_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        bcs = bot.get("broadcasts") or []
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not bcs:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_broadcasts'), self._t('create_broadcast'),
                    lambda b=bot_id: self._create_new_broadcast(b)
                )))
            return items
        items.append(Text(
            text=self._t('create_broadcast'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._create_new_broadcast(b)
        ))
        items.append(Divider())
        for idx, bc in enumerate(bcs):
            bc_id = bc.get("id")
            bname = str(bc.get("name") or self._t('default_broadcast_name', n=idx + 1))
            st_lbl = self._t('broadcast_status_on') if bc.get("enabled", True) else self._t('broadcast_status_off')
            sched_s = self._format_broadcast_schedule_summary(bc)
            items.append(Header(text=f"{bname} — {st_lbl} ({sched_s})"))
            items.append(Text(
                text=self._t('edit_broadcast'),
                icon='msg_edit',
                create_sub_fragment=lambda b=bot_id, bid=bc_id: self.create_broadcast_edit_submenu(b, bid)
            ))
            items.append(Text(
                text=self._t('delete_broadcast'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, bid=bc_id, nm=bname: self._confirm_delete_broadcast(b, bid, nm)
            ))
            if idx < len(bcs) - 1:
                items.append(Divider())
        return items
