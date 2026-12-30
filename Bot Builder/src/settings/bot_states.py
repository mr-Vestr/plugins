from ..core.deps import *

class _Bot_Settings_bot_states_13Mixin:
    def create_bot_states_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        slist = self._get_bot_states_list(bot)
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not slist:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_bot_states'), self._t('add_state_btn'),
                    lambda b=bot_id: self._show_bot_state_input_sheet(b)
                )))
            return items
        items.append(Text(
            text=self._t('add_state_btn'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._show_bot_state_input_sheet(b)
        ))
        items.append(Divider())
        for idx, sname in enumerate(slist):
            items.append(Header(text=str(sname)))
            items.append(Text(
                text=self._t('rename_btn'),
                icon='msg_edit',
                on_click=lambda c, b=bot_id, sn=sname: self._show_bot_state_input_sheet(b, old_name=sn)
            ))
            items.append(Text(
                text=self._t('delete'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, sn=sname: self._confirm_delete_bot_state(b, sn)
            ))
            if idx < len(slist) - 1:
                items.append(Divider())
        return items
