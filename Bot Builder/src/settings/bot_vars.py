from ..core.deps import *

class _Bot_Settings_bot_vars_12Mixin:
    def create_bot_vars_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        vlist = self._get_bot_vars_list_full(bot)
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not vlist:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_bot_vars'), self._t('add_var_btn'),
                    lambda b=bot_id: self._show_bot_var_input_sheet(b)
                )))
            return items
        items.append(Text(
            text=self._t('add_var_btn'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._show_bot_var_input_sheet(b)
        ))
        items.append(Divider())
        ttl_presets = [0, 1, 6, 12, 24, 48]
        for idx, entry in enumerate(vlist):
            vname = entry["name"]
            vttl = float(entry.get("ttl_hours", 0) or 0)
            is_cust = bool(entry.get("custom_ttl", False))
            if vttl in ttl_presets and not is_cust:
                t_idx = ttl_presets.index(vttl)
            else:
                t_idx = len(ttl_presets)
            items.append(Header(text=str(vname)))
            items.append(Text(
                text=self._t('rename_btn'),
                icon='msg_edit',
                on_click=lambda c, b=bot_id, vn=vname: self._show_bot_var_input_sheet(b, old_name=vn)
            ))
            items.append(Selector(
                key=f"bb_bvar_ttl_{bot_id}_{idx}_{vname}",
                text=self._t('var_ttl_label'),
                items=[self._t('var_ttl_0'), self._t('var_ttl_1'), self._t('var_ttl_6'), self._t('var_ttl_12'), self._t('var_ttl_24'), self._t('var_ttl_48'), self._t('var_ttl_custom')],
                default=t_idx,
                icon='msg_calendar',
                on_change=lambda v, b=bot_id, vn=vname, tp=ttl_presets: self._update_bot_var_ttl_preset(b, vn, int(v), tp)
            ))
            if t_idx == len(ttl_presets):
                items.append(Input(
                    key=f"bb_bvar_ttlc_{bot_id}_{idx}_{vname}",
                    text=self._t('var_ttl_hours_label'),
                    default=str(int(vttl) if vttl.is_integer() else vttl),
                    icon='msg_calendar',
                    on_change=lambda v, b=bot_id, vn=vname: self._update_bot_var_ttl_hours(b, vn, v)
                ))
            items.append(Text(
                text=self._t('delete'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, vn=vname: self._confirm_delete_bot_var(b, vn)
            ))
            if idx < len(vlist) - 1:
                items.append(Divider())
        return items
