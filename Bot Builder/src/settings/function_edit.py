from ..core.deps import *

class _Bot_Settings_function_edit_10Mixin:
    def create_function_edit_submenu(self, bot_id, fn_id, path=None):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        fn_obj = None
        for f in (bot.get("functions") or []):
            if str(f.get("id")) == str(fn_id):
                fn_obj = f
                break
        if not fn_obj:
            return [Text(text=self._t('nothing_here'))]
        steps = self._get_step_list_by_path(fn_obj, path)
        if steps is None:
            return [Text(text=self._t('nothing_here'))]
        path_key = "_".join(f"{i}{b}" for i, b in (path or ())) or "root"
        items = []
        if not path:
            items.append(Header(text=self._t('main_section')))
            items.append(Input(
                key=f"bb_fn_name_{bot_id}_{fn_id}",
                text=self._t('processor_name'),
                default=str(fn_obj.get("name") or ""),
                icon='msg_edit',
                on_change=lambda val, b=bot_id, fi=fn_id: self._update_function_name(b, fi, val)
            ))
            items.append(Divider())
        items.append(Text(
            text=self._t('add_step'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, fi=fn_id, p=path: self._pick_add_step_dialog(b, fi, p)
        ))
        if len(steps) > 1:
            items.append(Text(
                text=self._t('operations_order'),
                icon='msg_list',
                create_sub_fragment=lambda b=bot_id, fi=fn_id, p=path: self.create_function_steps_reorder_submenu(b, fi, p)
            ))
        cond_types = [
            ("has_state", "cond_has_state"),
            ("not_has_state", "cond_not_has_state"),
            ("var_eq", "cond_var_eq"),
            ("var_neq", "cond_var_neq"),
            ("var_contains", "cond_var_contains"),
            ("var_gt", "cond_var_gt"),
            ("var_lt", "cond_var_lt"),
            ("var_empty", "cond_var_empty"),
            ("cell_eq", "cond_cell_eq"),
            ("cell_neq", "cond_cell_neq"),
            ("cell_contains", "cond_cell_contains"),
            ("cell_gt", "cond_cell_gt"),
            ("cell_lt", "cond_cell_lt"),
            ("cell_empty", "cond_cell_empty"),
            ("text_eq", "cond_text_eq"),
            ("text_neq", "cond_text_neq"),
            ("text_contains", "cond_text_contains"),
            ("text_not_contains", "cond_text_not_contains"),
            ("text_starts_with", "cond_text_starts_with"),
            ("text_ends_with", "cond_text_ends_with"),
            ("text_empty", "cond_text_empty"),
            ("user_id_eq", "cond_user_id_eq"),
            ("user_id_neq", "cond_user_id_neq"),
            ("user_id_in", "cond_user_id_in"),
            ("chat_id_eq", "cond_chat_id_eq"),
            ("chat_id_neq", "cond_chat_id_neq"),
            ("first_name_eq", "cond_first_name_eq"),
            ("first_name_contains", "cond_first_name_contains"),
            ("last_name_eq", "cond_last_name_eq"),
            ("last_name_contains", "cond_last_name_contains"),
            ("full_name_contains", "cond_full_name_contains"),
            ("username_eq", "cond_username_eq"),
            ("username_contains", "cond_username_contains"),
            ("has_username", "cond_has_username"),
            ("no_username", "cond_no_username"),
            ("lang_eq", "cond_lang_eq"),
            ("lang_neq", "cond_lang_neq"),
            ("is_premium", "cond_is_premium"),
            ("not_premium", "cond_not_premium"),
            ("is_bot", "cond_is_bot"),
            ("not_bot", "cond_not_bot"),
        ]
        for s_idx, st in enumerate(steps):
            stype = st.get("type", "")
            items.append(Divider())
            items.append(Header(text=f"{self._t('step_n', n=s_idx + 1)} — {self._step_type_title(stype)}"))
            sk = f"bb_st_{bot_id}_{fn_id}_{path_key}_{s_idx}"
            if stype == "send_to_user":
                msg_map_st = {str(m.get("id")): m for m in (bot.get("messages") or [])}
                sel_mid = str(st.get("message_id") or "")
                sel_m = msg_map_st.get(sel_mid)
                sel_m_lbl = str(sel_m.get("name") or sel_mid) if sel_m else self._t('message_not_selected')
                items.append(Text(
                    text=self._t('message_text_and_buttons'),
                    subtext=sel_m_lbl,
                    icon='msg_edit',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_message_dialog(b, fi, p, idx)
                ))
            elif stype == "forward_to_id":
                items.append(Input(
                    key=f"{sk}_tid",
                    text=self._t('target_id_label'),
                    subtext=self._t('target_id_empty_hint'),
                    default=str(st.get("target_id") or ""),
                    icon='msg_forward',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "target_id", v)
                ))
            elif stype == "notify_id":
                items.append(Input(
                    key=f"{sk}_tid",
                    text=self._t('target_id_label'),
                    subtext=self._t('target_id_empty_hint'),
                    default=str(st.get("target_id") or ""),
                    icon='msg_send',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "target_id", v)
                ))
                msg_map_st = {str(m.get("id")): m for m in (bot.get("messages") or [])}
                sel_mid = str(st.get("message_id") or "")
                sel_m = msg_map_st.get(sel_mid)
                sel_m_lbl = str(sel_m.get("name") or sel_mid) if sel_m else self._t('message_not_selected')
                items.append(Text(
                    text=self._t('message_text_and_buttons'),
                    subtext=sel_m_lbl,
                    icon='msg_edit',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_message_dialog(b, fi, p, idx)
                ))
            elif stype in ("add_state", "remove_state"):
                cur_sn = str(st.get("state") or "")
                items.append(Text(
                    text=self._t('state_name_label'),
                    subtext=cur_sn or self._t('choose_state_label'),
                    icon='msg_edit',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_state_sheet(b, fi, p, idx, "state")
                ))
            elif stype == "set_var":
                cur_vn = str(st.get("name") or "")
                items.append(Text(
                    text=self._t('var_name_label'),
                    subtext=cur_vn or self._t('choose_var_label'),
                    icon='msg_edit',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_var_sheet(b, fi, p, idx, "name")
                ))
                items.append(Input(
                    key=f"{sk}_vv",
                    text=self._t('var_value_label'),
                    default=str(st.get("value") or ""),
                    icon='msg_photo_text2',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "value", v)
                ))
                modes = ["set", "add", "append"]
                cur_m = st.get("mode", "set")
                m_idx = modes.index(cur_m) if cur_m in modes else 0
                items.append(Selector(
                    key=f"{sk}_vm",
                    text=self._t('var_mode_label'),
                    items=[self._t('var_mode_set'), self._t('var_mode_add'), self._t('var_mode_append')],
                    default=m_idx,
                    icon='msg_settings',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, ml=modes: self._update_step_field(b, fi, p, idx, "mode", ml[int(v) if 0 <= int(v) < len(ml) else 0])
                ))
            elif stype == "delete_var":
                cur_vn = str(st.get("name") or "")
                items.append(Text(
                    text=self._t('var_name_label'),
                    subtext=cur_vn or self._t('choose_var_label'),
                    icon='msg_delete',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_var_sheet(b, fi, p, idx, "name")
                ))
            elif stype == "set_cell":
                cur_c = str(st.get("column") or "")
                items.append(Text(
                    text=self._t('col_name_label'),
                    subtext=cur_c or self._t('choose_column_label'),
                    icon='msg_list',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_column_sheet(b, fi, p, idx, "column")
                ))
                c_modes = ["replace", "append"]
                cur_cm = str(st.get("mode") or "replace")
                cm_idx = c_modes.index(cur_cm) if cur_cm in c_modes else 0
                items.append(Selector(
                    key=f"{sk}_cm",
                    text=self._t('cell_mode_label'),
                    items=[self._t('cell_mode_replace'), self._t('cell_mode_append')],
                    default=cm_idx,
                    icon='msg_settings',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, ml=c_modes: self._update_step_field_reload(b, fi, p, idx, "mode", ml[int(v) if 0 <= int(v) < len(ml) else 0])
                ))
                if cur_cm == "append":
                    a_types = ["number", "text"]
                    cur_at = str(st.get("append_type") or "text")
                    at_idx = a_types.index(cur_at) if cur_at in a_types else 1
                    items.append(Selector(
                        key=f"{sk}_cat",
                        text=self._t('cell_append_type_label'),
                        items=[self._t('cell_append_number'), self._t('cell_append_text')],
                        default=at_idx,
                        icon='msg_add',
                        on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, al=a_types: self._update_step_field_reload(b, fi, p, idx, "append_type", al[int(v) if 0 <= int(v) < len(al) else 0])
                    ))
                    if cur_at == "number":
                        m_ops = ["add", "sub", "mul", "div", "pow", "mod", "floordiv"]
                        m_labels = [
                            self._t('cell_op_add'),
                            self._t('cell_op_sub'),
                            self._t('cell_op_mul'),
                            self._t('cell_op_div'),
                            self._t('cell_op_pow'),
                            self._t('cell_op_mod'),
                            self._t('cell_op_floordiv'),
                        ]
                        cur_op = str(st.get("math_op") or "add")
                        op_idx = m_ops.index(cur_op) if cur_op in m_ops else 0
                        items.append(Selector(
                            key=f"{sk}_cop",
                            text=self._t('cell_math_op_label'),
                            items=m_labels,
                            default=op_idx,
                            icon='msg_stats',
                            on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, ol=m_ops: self._update_step_field(b, fi, p, idx, "math_op", ol[int(v) if 0 <= int(v) < len(ol) else 0])
                        ))
                        items.append(Input(
                            key=f"{sk}_cv",
                            text=self._t('cell_value_label'),
                            default=str(st.get("value") or ""),
                            icon='msg_edit',
                            on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "value", v)
                        ))
                    else:
                        items.append(Input(
                            key=f"{sk}_cv",
                            text=self._t('cell_value_label'),
                            default=str(st.get("value") or ""),
                            icon='msg_edit',
                            on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "value", v)
                        ))
                        cur_sep = st.get("separator")
                        if cur_sep is None:
                            cur_sep = "\\n"
                        items.append(Input(
                            key=f"{sk}_csep",
                            text=self._t('cell_separator_label'),
                            default=str(cur_sep),
                            icon='msg_photo_text2',
                            on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "separator", v)
                        ))
                else:
                    items.append(Input(
                        key=f"{sk}_cv",
                        text=self._t('cell_value_label'),
                        default=str(st.get("value") or ""),
                        icon='msg_edit',
                        on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "value", v)
                    ))
            elif stype == "delete_cell":
                cur_c = str(st.get("column") or "")
                items.append(Text(
                    text=self._t('col_name_label'),
                    subtext=cur_c or self._t('choose_column_label'),
                    icon='msg_list',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_column_sheet(b, fi, p, idx, "column")
                ))
            elif stype == "write_log":
                levels = ["INFO", "WARN", "ERROR"]
                cur_l = st.get("level", "INFO")
                l_idx = levels.index(cur_l) if cur_l in levels else 0
                items.append(Selector(
                    key=f"{sk}_ll",
                    text=self._t('log_level_label'),
                    items=levels,
                    default=l_idx,
                    icon='msg_info',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, lv=levels: self._update_step_field(b, fi, p, idx, "level", lv[int(v) if 0 <= int(v) < len(lv) else 0])
                ))
                items.append(Input(
                    key=f"{sk}_lt",
                    text=self._t('log_text_label'),
                    default=str(st.get("text") or ""),
                    icon='msg_photo_text2',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "text", v)
                ))
            elif stype == "block_user":
                b_acts = ["block", "unblock"]
                cur_ba = st.get("action", "block")
                ba_idx = b_acts.index(cur_ba) if cur_ba in b_acts else 0
                items.append(Selector(
                    key=f"{sk}_ba",
                    text=self._t('block_action_label'),
                    items=[self._t('block_do_block'), self._t('block_do_unblock')],
                    default=ba_idx,
                    icon='msg_block',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx, al=b_acts: self._update_step_field(b, fi, p, idx, "action", al[int(v) if 0 <= int(v) < len(al) else 0])
                ))
                items.append(Input(
                    key=f"{sk}_bt",
                    text=self._t('block_target_hint'),
                    default=str(st.get("target_id") or ""),
                    icon='msg_contacts',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "target_id", str(v or "").strip())
                ))
            elif stype == "delay":
                items.append(Input(
                    key=f"{sk}_ds",
                    text=self._t('delay_seconds_label'),
                    default=str(st.get("seconds", 1)),
                    icon='msg_stories_timer',
                    on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "seconds", self._parse_float_safe(v, 1.0))
                ))
            elif stype == "python_code":
                items.append(Text(
                    text=self._t('edit_python_code'),
                    subtext=(str(st.get("code") or "").replace("\n", " ")[:40] or self._t('python_code_hint')[:40]),
                    icon='msg_edit',
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._show_step_python_code_editor_sheet(b, fi, p, idx)
                ))
            elif stype == "if_else":
                ct_keys = [c[0] for c in cond_types]
                cur_ct = st.get("cond_type", "has_state")
                ct_idx = ct_keys.index(cur_ct) if cur_ct in ct_keys else 0
                cur_ct_label = self._t(cond_types[ct_idx][1]) if 0 <= ct_idx < len(cond_types) else ""
                items.append(Text(
                    text=self._t('cond_type_label'),
                    subtext=cur_ct_label,
                    icon='msg_settings',
                    accent=False,
                    on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx, ct=cond_types: self._pick_step_cond_type_sheet(b, fi, p, idx, ct)
                ))
                if cur_ct.startswith("cell_"):
                    cur_ck = str(st.get("cond_key") or "")
                    items.append(Text(
                        text=self._t('col_name_label'),
                        subtext=cur_ck or self._t('choose_column_label'),
                        icon='msg_list',
                        accent=False,
                        on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._pick_step_column_sheet(b, fi, p, idx, "cond_key")
                    ))
                elif cur_ct.startswith("var_"):
                    items.append(Input(
                        key=f"{sk}_ck",
                        text=self._t('var_name_label'),
                        default=str(st.get("cond_key") or ""),
                        icon='msg_edit',
                        on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "cond_key", str(v or "").strip())
                    ))
                if cur_ct not in ("var_empty", "cell_empty", "text_empty", "has_username", "no_username", "is_premium", "not_premium", "is_bot", "not_bot"):
                    items.append(Input(
                        key=f"{sk}_cv",
                        text=self._t('cond_value_label'),
                        default=str(st.get("cond_value") or ""),
                        icon='msg_edit',
                        on_change=lambda v, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._update_step_field(b, fi, p, idx, "cond_value", v)
                    ))
                then_path = tuple(path or ()) + ((s_idx, "then"),)
                else_path = tuple(path or ()) + ((s_idx, "else"),)
                items.append(Text(
                    text=self._t('then_branch', n=len(st.get("then_steps") or [])),
                    icon='msg_arrow_forward',
                    accent=False,
                    create_sub_fragment=lambda b=bot_id, fi=fn_id, tp=then_path: self.create_function_edit_submenu(b, fi, tp)
                ))
                items.append(Text(
                    text=self._t('else_branch', n=len(st.get("else_steps") or [])),
                    icon='msg_arrow_forward',
                    accent=False,
                    create_sub_fragment=lambda b=bot_id, fi=fn_id, ep=else_path: self.create_function_edit_submenu(b, fi, ep)
                ))
            items.append(Text(
                text=self._t('delete_step'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, fi=fn_id, p=path, idx=s_idx: self._confirm_delete_step(b, fi, p, idx)
            ))
        return items
