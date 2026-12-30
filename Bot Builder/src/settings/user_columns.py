from ..core.deps import *

class _Bot_Settings_user_columns_14Mixin:
    def create_user_columns_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        cols = list(bot.get("user_columns") or [])
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not cols:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_columns'), self._t('add_column'),
                    lambda b=bot_id: self._show_column_input_sheet(b)
                )))
            return items
        items.append(Text(
            text=self._t('add_column'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._show_column_input_sheet(b)
        ))
        items.append(Divider())
        for idx, c_name in enumerate(cols):
            items.append(Header(text=str(c_name)))
            items.append(Text(
                text=self._t('rename_btn'),
                icon='msg_edit',
                on_click=lambda c, b=bot_id, cn=c_name: self._show_column_input_sheet(b, old_name=cn)
            ))
            items.append(Text(
                text=self._t('delete_column'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, cn=c_name: self._confirm_delete_user_column(b, cn)
            ))
            if idx < len(cols) - 1:
                items.append(Divider())
        return items
