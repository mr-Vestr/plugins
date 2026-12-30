from ..core.deps import *

class _Bot_Settings_handler_edit_4Mixin:
    def create_handler_edit_submenu(self, bot_id, h_type, h_id):
        self._current_bot_id = bot_id
        self._current_h_type = h_type
        self._current_h_id = h_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        hs = (bot.get("handlers") or {}).get(h_type, [])
        handler = None
        for h in hs:
            if str(h.get("id")) == str(h_id):
                handler = h
                break
        if not handler:
            return [Text(text=self._t('nothing_here'))]
        trig_keys = {
            "commands": "trigger_command",
            "texts": "trigger_text",
            "callbacks": "trigger_callback",
            "links": "trigger_link",
        }
        items = []
        items.append(Header(text=self._t('main_section')))
        _trig_val = str(handler.get("trigger") or "")
        _trig_item_kw = dict(
            text=self._t(trig_keys.get(h_type, "trigger_command")),
            icon='msg_edit',
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._edit_trigger_value_dialog(b, ht, hi)
        )
        if h_type == "texts":
            _trig_item_kw["subtext"] = self._t('trigger_text_any_hint')
        elif _trig_val:
            _trig_item_kw["subtext"] = _trig_val
        items.append(Text(**_trig_item_kw))
        items.append(Text(
            text=self._t('message_text'),
            subtext=self._t('message_text_sub', placeholders="{id}, {name}, {username}, {states}, {var.X}, {data.X}"),
            icon='msg_photo_text2',
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._edit_handler_message_text(b, ht, hi)
        ))
        if h_type == "commands":
            show_menu = bool(handler.get("show_in_menu", False))
            items.append(Switch(
                key=f"bb_sm_{bot_id}_{h_id}",
                text=self._t('show_in_menu'),
                icon='msg_list',
                default=show_menu,
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._toggle_cmd_menu(b, ht, hi, val)
            ))
            if show_menu:
                items.append(Input(
                    key=f"bb_cd_{bot_id}_{h_id}",
                    text=self._t('command_desc'),
                    default=str(handler.get("command_description") or ""),
                    icon='msg_edit',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._update_handler_field(b, ht, hi, "command_description", val)
                ))
        if h_type == "callbacks":
            items.append(Switch(
                key=f"bb_rep_{bot_id}_{h_id}",
                text=self._t('replace_message'),
                icon='msg_replace',
                default=bool(handler.get("replace_message", False)),
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._update_handler_field(b, ht, hi, "replace_message", bool(val))
            ))
        items.append(Divider())
        items.append(Header(text=self._t('functions_block')))
        items.append(Text(
            text=self._t('attach_processor'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._pick_attach_function(b, ht, hi)
        ))
        fn_map = {str(fn.get("id")): fn for fn in (bot.get("functions") or [])}
        attached_fns = handler.get("functions") or []
        for f_idx, fid in enumerate(attached_fns):
            fn_obj = fn_map.get(str(fid))
            fn_title = str(fn_obj.get("name") or fid) if fn_obj else f"[{fid}]"
            items.append(Text(
                text=f"{f_idx + 1}. {fn_title}",
                icon='msg_settings',
                on_click=lambda c, b=bot_id, ht=h_type, hi=h_id, idx=f_idx, nm=fn_title: self._attached_function_actions_dialog(b, ht, hi, idx, nm)
            ))
        items.append(Divider())
        items.append(Header(text=self._t('buttons')))
        items.append(Text(
            text=self._t('create_button'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._add_handler_button(b, ht, hi)
        ))
        buttons = handler.get("buttons") or []
        for b_idx, btn in enumerate(buttons):
            items.append(Divider())
            items.append(Header(text=self._t('button_n', n=b_idx + 1)))
            items.append(Input(
                key=f"bb_bt_{bot_id}_{h_id}_{b_idx}",
                text=self._t('button_title'),
                default=str(btn.get("text") or ""),
                icon='msg_edit',
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "text", val)
            ))
            type_list = ["inline", "reply", "in_message"]
            cur_type = btn.get("type", "inline")
            act_val = type_list.index(cur_type) if cur_type in type_list else 0
            items.append(Selector(
                key=f"bb_ba_{bot_id}_{h_id}_{b_idx}",
                text=self._t('button_action'),
                items=[self._t('action_inline'), self._t('action_reply'), self._t('action_in_msg')],
                default=act_val,
                icon='msg_bot',
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_type(b, ht, hi, idx, val)
            ))
            if cur_type == "inline":
                sub_list = ["callback", "url", "webapp", "copy"]
                cur_sub = btn.get("sub_action", "callback")
                s_idx = sub_list.index(cur_sub) if cur_sub in sub_list else 0
                items.append(Selector(
                    key=f"bb_bs_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('sub_action'),
                    items=[self._t('sub_callback'), self._t('sub_url'), self._t('sub_webapp'), self._t('sub_copy')],
                    default=s_idx,
                    icon='msg_settings',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx, sl=sub_list: self._update_button_sub(b, ht, hi, idx, sl[int(val) if 0 <= int(val) < len(sl) else 0])
                ))
                items.append(Input(
                    key=f"bb_bv_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('button_value_generic'),
                    default=str(btn.get("value") or ""),
                    icon='msg_link2',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "value", val)
                ))
            elif cur_type == "in_message":
                sub_list = ["callback", "url", "webapp", "copy"]
                cur_sub = btn.get("sub_action", "callback")
                s_idx = sub_list.index(cur_sub) if cur_sub in sub_list else 0
                items.append(Selector(
                    key=f"bb_bs_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('sub_action'),
                    items=[self._t('sub_callback'), self._t('sub_url'), self._t('sub_webapp'), self._t('sub_copy')],
                    default=s_idx,
                    icon='msg_settings',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx, sl=sub_list: self._update_button_sub(b, ht, hi, idx, sl[int(val) if 0 <= int(val) < len(sl) else 0])
                ))
                items.append(Input(
                    key=f"bb_bv_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('button_value_generic'),
                    default=str(btn.get("value") or ""),
                    icon='msg_link2',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "value", val)
                ))
            else:
                sub_list = ["none", "contact"]
                cur_sub = btn.get("sub_action", "none")
                s_idx = sub_list.index(cur_sub) if cur_sub in sub_list else 0
                items.append(Selector(
                    key=f"bb_bs_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('sub_action'),
                    items=[self._t('sub_none'), self._t('sub_contact')],
                    default=s_idx,
                    icon='msg_settings',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx, sl=sub_list: self._update_button_sub(b, ht, hi, idx, sl[int(val) if 0 <= int(val) < len(sl) else 0])
                ))
            items.append(Input(
                key=f"bb_be_{bot_id}_{h_id}_{b_idx}",
                text=self._t('button_emoji'),
                subtext=self._t('button_emoji_sub'),
                default=str(btn.get("emoji_id") or ""),
                icon='msg_emoji_activities',
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "emoji_id", str(val or "").strip())
            ))
            color_map = ["default", "green", "red", "accent"]
            c_idx = color_map.index(btn.get("color", "default")) if btn.get("color", "default") in color_map else 0
            items.append(Selector(
                key=f"bb_bc_{bot_id}_{h_id}_{b_idx}",
                text=self._t('button_color'),
                items=[self._t('color_default'), self._t('color_green'), self._t('color_red'), self._t('color_accent')],
                default=c_idx,
                icon='msg_palette',
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "color", color_map[int(val) if 0 <= int(val) < 4 else 0])
            ))
            if b_idx > 0:
                lay_val = 1 if btn.get("same_row", False) else 0
                items.append(Selector(
                    key=f"bb_bl_{bot_id}_{h_id}_{b_idx}",
                    text=self._t('button_layout'),
                    items=[self._t('layout_new_row'), self._t('layout_same_row')],
                    default=lay_val,
                    icon='msg_list',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._update_button_field(b, ht, hi, idx, "same_row", bool(int(val) == 1))
                ))
            items.append(Text(
                text=self._t('delete_button'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, ht=h_type, hi=h_id, idx=b_idx: self._confirm_delete_button(b, ht, hi, idx)
            ))
        return items
