from ..core.deps import *

class _Bot_Settings_message_edit_8Mixin:
    def create_message_edit_submenu(self, bot_id, msg_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        msg_obj = None
        for m in (bot.get("messages") or []):
            if str(m.get("id")) == str(msg_id):
                msg_obj = m
                break
        if not msg_obj:
            return [Text(text=self._t('nothing_here'))]
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        items.append(Header(text=self._t('main_section')))
        items.append(Input(
            key=f"bb_msg_name_{bot_id}_{msg_id}",
            text=self._t('message_name'),
            default=str(msg_obj.get("name") or ""),
            icon='msg_edit',
            on_change=lambda val, b=bot_id, mi=msg_id: self._update_message_field(b, mi, "name", val)
        ))
        if ctx:
            items.append(Custom(view=self._create_inline_message_editor_view(ctx, bot_id, msg_id)))
        items.append(Divider())
        items.append(Header(text=self._t('files_section')))
        items.append(Text(
            text=self._t('attach_media_btn'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, m=msg_id: self._pick_message_attachment_dialog(b, m)
        ))
        for p_idx, p_path in enumerate(list(msg_obj.get("rich_photos") or [])):
            fname = os.path.basename(str(p_path))
            try:
                sz = os.path.getsize(str(p_path))
                sz_str = f"{sz / 1024:.1f} KB" if sz >= 1024 else f"{sz} B"
            except Exception:
                sz_str = ""
            items.append(Text(
                text=fname,
                subtext=sz_str,
                icon='msg_copy_photo',
                on_click=lambda anchor_v, b=bot_id, m=msg_id, idx=p_idx, p=str(p_path): self._show_message_attachment_options(b, m, True, idx, p, anchor_v)
            ))
        for d_idx, d_path in enumerate(list(msg_obj.get("rich_documents") or [])):
            fname = os.path.basename(str(d_path))
            try:
                sz = os.path.getsize(str(d_path))
                sz_str = f"{sz / 1024:.1f} KB" if sz >= 1024 else f"{sz} B"
            except Exception:
                sz_str = ""
            items.append(Text(
                text=fname,
                subtext=sz_str,
                icon='msg_archive',
                on_click=lambda anchor_v, b=bot_id, m=msg_id, idx=d_idx, p=str(d_path): self._show_message_attachment_options(b, m, False, idx, p, anchor_v)
            ))
        items.append(Divider())
        items.append(Header(text=self._t('buttons')))
        items.append(Text(
            text=self._t('create_button'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, mi=msg_id: self._add_message_button(b, mi)
        ))
        buttons = msg_obj.get("buttons") or []
        for b_idx, btn in enumerate(buttons):
            items.append(Divider())
            items.append(Header(text=self._t('button_n', n=b_idx + 1)))
            items.append(Input(
                key=f"bb_mbt_{bot_id}_{msg_id}_{b_idx}",
                text=self._t('button_title'),
                default=str(btn.get("text") or ""),
                icon='msg_edit',
                on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_field(b, mi, idx, "text", val)
            ))
            type_list = ["inline", "reply", "in_message"]
            cur_type = btn.get("type", "inline")
            act_val = type_list.index(cur_type) if cur_type in type_list else 0
            items.append(Selector(
                key=f"bb_mba_{bot_id}_{msg_id}_{b_idx}",
                text=self._t('button_action'),
                items=[self._t('action_inline'), self._t('action_reply'), self._t('action_in_msg')],
                default=act_val,
                icon='msg_bot',
                on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_type(b, mi, idx, val)
            ))
            if cur_type in ("inline", "in_message"):
                sub_list = ["callback", "url", "webapp", "copy"]
                cur_sub = btn.get("sub_action", "callback")
                s_idx = sub_list.index(cur_sub) if cur_sub in sub_list else 0
                items.append(Selector(
                    key=f"bb_mbs_{bot_id}_{msg_id}_{b_idx}",
                    text=self._t('sub_action'),
                    items=[self._t('sub_callback'), self._t('sub_url'), self._t('sub_webapp'), self._t('sub_copy')],
                    default=s_idx,
                    icon='msg_settings',
                    on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx, sl=sub_list: self._update_msg_button_sub(b, mi, idx, sl[int(val) if 0 <= int(val) < len(sl) else 0])
                ))
                items.append(Input(
                    key=f"bb_mbv_{bot_id}_{msg_id}_{b_idx}",
                    text=self._t('button_value_generic'),
                    default=str(btn.get("value") or ""),
                    icon='msg_link2',
                    on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_field(b, mi, idx, "value", val)
                ))
            else:
                sub_list = ["none", "contact"]
                cur_sub = btn.get("sub_action", "none")
                s_idx = sub_list.index(cur_sub) if cur_sub in sub_list else 0
                items.append(Selector(
                    key=f"bb_mbs_{bot_id}_{msg_id}_{b_idx}",
                    text=self._t('sub_action'),
                    items=[self._t('sub_none'), self._t('sub_contact')],
                    default=s_idx,
                    icon='msg_settings',
                    on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx, sl=sub_list: self._update_msg_button_sub(b, mi, idx, sl[int(val) if 0 <= int(val) < len(sl) else 0])
                ))
            items.append(Input(
                key=f"bb_mbe_{bot_id}_{msg_id}_{b_idx}",
                text=self._t('button_emoji'),
                subtext=self._t('button_emoji_sub'),
                default=str(btn.get("emoji_id") or ""),
                icon='msg_emoji_activities',
                on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_field(b, mi, idx, "emoji_id", str(val or "").strip())
            ))
            color_map = ["default", "green", "red", "accent"]
            c_idx = color_map.index(btn.get("color", "default")) if btn.get("color", "default") in color_map else 0
            items.append(Selector(
                key=f"bb_mbc_{bot_id}_{msg_id}_{b_idx}",
                text=self._t('button_color'),
                items=[self._t('color_default'), self._t('color_green'), self._t('color_red'), self._t('color_accent')],
                default=c_idx,
                icon='msg_palette',
                on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_field(b, mi, idx, "color", color_map[int(val) if 0 <= int(val) < 4 else 0])
            ))
            if b_idx > 0:
                lay_val = 1 if btn.get("same_row", False) else 0
                items.append(Selector(
                    key=f"bb_mbl_{bot_id}_{msg_id}_{b_idx}",
                    text=self._t('button_layout'),
                    items=[self._t('layout_new_row'), self._t('layout_same_row')],
                    default=lay_val,
                    icon='msg_list',
                    on_change=lambda val, b=bot_id, mi=msg_id, idx=b_idx: self._update_msg_button_field(b, mi, idx, "same_row", bool(int(val) == 1))
                ))
            items.append(Text(
                text=self._t('delete_button'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, mi=msg_id, idx=b_idx: self._confirm_delete_msg_button(b, mi, idx)
            ))
        return items
