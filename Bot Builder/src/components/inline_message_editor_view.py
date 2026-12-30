from ..core.deps import *

class _Bot_Ui_create_inline_message_editor_view_22Mixin:
    def _create_inline_message_editor_view(self, context, bot_id, msg_id):
        dp = AndroidUtilities.dp
        frag = get_last_fragment()
        prov = frag.getResourceProvider() if (frag and hasattr(frag, "getResourceProvider")) else None
        bot = self._get_bot(bot_id)
        msg_obj = None
        for m in ((bot or {}).get("messages") or []):
            if str(m.get("id")) == str(msg_id):
                msg_obj = m
                break

        container = LinearLayout(context)
        container.setOrientation(LinearLayout.VERTICAL)
        try:
            container.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite))
        except Exception:
            pass

        EditTextCellCls = find_class("org.telegram.ui.Cells.EditTextCell")
        edit = None
        text_cell_view = None
        if EditTextCellCls is not None:
            try:
                text_cell_view = EditTextCellCls(context, self._t('message_text_inline_hint'), True, False, jint(4096), prov)
                try:
                    text_cell_view.setShowLimitWhenNear(jint(60))
                except Exception:
                    pass
                edit = text_cell_view.editText
                text_cell_view.setText(str((msg_obj or {}).get("text") or ""))
                container.addView(text_cell_view, LayoutHelper.createLinear(-1, -2))
            except Exception:
                text_cell_view = None
                edit = None

        if edit is None:
            edit_wrap = LinearLayout(context)
            edit_wrap.setOrientation(LinearLayout.VERTICAL)
            edit_wrap.setPadding(dp(21), dp(10), dp(21), dp(6))
            edit = EditTextBoldCursor(context)
            edit.setText(str((msg_obj or {}).get("text") or ""))
            edit.setHint(self._t('message_text_inline_hint'))
            edit.setSingleLine(False)
            edit.setMinLines(2)
            edit.setMaxLines(12)
            edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
            edit.setBackground(None)
            try:
                edit.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
                edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
                edit.setCursorColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader))
            except Exception:
                pass
            edit_wrap.addView(edit, LayoutHelper.createLinear(-1, -2))
            container.addView(edit_wrap, LayoutHelper.createLinear(-1, -2))

        def _highlight_tokens(editable):
            if editable is None:
                return
            try:
                old_spans = editable.getSpans(0, editable.length(), ForegroundColorSpan)
                if old_spans is not None:
                    for sp in old_spans:
                        editable.removeSpan(sp)
                try:
                    t_color = Theme.getColor(Theme.key_windowBackgroundWhiteBlueText4)
                except Exception:
                    t_color = Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader)
                for m_tok in re.finditer(r"\{[^{}]+\}", str(editable or "")):
                    editable.setSpan(ForegroundColorSpan(t_color), m_tok.start(), m_tok.end(), 33)
                URLSpanCls = find_class("android.text.style.URLSpan")
                if URLSpanCls is not None:
                    uspans = editable.getSpans(0, editable.length(), URLSpanCls)
                    if uspans is not None:
                        for sp in uspans:
                            ls0 = max(0, int(editable.getSpanStart(sp)))
                            ls1 = min(editable.length(), int(editable.getSpanEnd(sp)))
                            if ls0 < ls1:
                                editable.setSpan(ForegroundColorSpan(t_color), ls0, ls1, 33)
            except Exception:
                pass

        def _editable_to_html(editable):
            if editable is None:
                return ""
            try:
                raw = editable.toString() if hasattr(editable, "toString") else str(editable)
                if not raw:
                    return ""
                n = len(raw)
                opens = {i: [] for i in range(n + 1)}
                closes = {i: [] for i in range(n + 1)}
                for cls_obj, tag_fn in [
                    (StyleSpan, lambda sp: "b" if sp.getStyle() == Typeface.BOLD else ("i" if sp.getStyle() == Typeface.ITALIC else None)),
                    (UnderlineSpan, lambda sp: "u"),
                    (StrikethroughSpan, lambda sp: "s"),
                ]:
                    spans = editable.getSpans(0, n, cls_obj)
                    if spans is not None:
                        for sp in spans:
                            t = tag_fn(sp)
                            if not t:
                                continue
                            s0 = max(0, int(editable.getSpanStart(sp)))
                            s1 = min(n, int(editable.getSpanEnd(sp)))
                            if s0 < s1:
                                opens[s0].append(f"<{t}>")
                                closes[s1].insert(0, f"</{t}>")
                TypefaceSpanCls = find_class("android.text.style.TypefaceSpan")
                if TypefaceSpanCls is not None:
                    tspans = editable.getSpans(0, n, TypefaceSpanCls)
                    if tspans is not None:
                        for sp in tspans:
                            if str(sp.getFamily() or "") == "monospace":
                                s0 = max(0, int(editable.getSpanStart(sp)))
                                s1 = min(n, int(editable.getSpanEnd(sp)))
                                if s0 < s1:
                                    opens[s0].append("<code>")
                                    closes[s1].insert(0, "</code>")
                URLSpanCls = find_class("android.text.style.URLSpan")
                if URLSpanCls is not None:
                    uspans = editable.getSpans(0, n, URLSpanCls)
                    if uspans is not None:
                        for sp in uspans:
                            u_val = str(sp.getURL() or "").strip()
                            if not u_val:
                                continue
                            s0 = max(0, int(editable.getSpanStart(sp)))
                            s1 = min(n, int(editable.getSpanEnd(sp)))
                            if s0 < s1:
                                opens[s0].append(f'<a href="{_html.escape(u_val, quote=True)}">')
                                closes[s1].insert(0, "</a>")
                has_tags = any(opens.values())
                if not has_tags:
                    return ""
                out_parts = []
                for idx in range(n):
                    if closes[idx]:
                        out_parts.extend(closes[idx])
                    if opens[idx]:
                        out_parts.extend(opens[idx])
                    out_parts.append(_html.escape(raw[idx]))
                if closes[n]:
                    out_parts.extend(closes[n])
                return "".join(out_parts)
            except Exception:
                return ""

        def _prompt_link_url(ed_txt, s0, s1):
            try:
                fr = get_last_fragment()
                ac = fr.getParentActivity() if fr else None
                if not ac or ed_txt is None:
                    return
                URLSpanCls = find_class("android.text.style.URLSpan")
                existing_url = ""
                overlapping = []
                if URLSpanCls is not None:
                    uspans = ed_txt.getSpans(s0, s1, URLSpanCls)
                    if uspans is not None:
                        for sp in uspans:
                            sp_s = int(ed_txt.getSpanStart(sp))
                            sp_e = int(ed_txt.getSpanEnd(sp))
                            if sp_s < s1 and sp_e > s0:
                                overlapping.append(sp)
                                if not existing_url:
                                    existing_url = str(sp.getURL() or "").strip()
                title_txt = str(self._t('fmt_link'))
                hint_txt = str(self._t('fmt_link_hint') or "https://...")
                sh, out_l, _ = self._picker_sheet_container(ac, fr, title_txt, hint_txt, ("UtyaDuck/26", 26))
                ib = LinearLayout(ac)
                ib.setOrientation(LinearLayout.VERTICAL)
                ib.setPadding(dp(14), dp(12), dp(14), dp(12))
                try:
                    ibg = GradientDrawable()
                    ibg.setShape(GradientDrawable.RECTANGLE)
                    ibg.setCornerRadius(dp(20))
                    ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                    ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
                    ib.setBackground(ibg)
                except Exception:
                    pass
                ed = EditTextBoldCursor(ac)
                ed.setHint(hint_txt)
                ed.setSingleLine(True)
                ed.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
                ed.setBackground(None)
                if existing_url:
                    ed.setText(existing_url)
                    try:
                        ed.setSelection(len(existing_url))
                    except Exception:
                        pass
                try:
                    ed.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
                    ed.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
                except Exception:
                    pass
                ib.addView(ed, LayoutHelper.createLinear(-1, -2))
                out_l.addView(ib, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
                def _on_ok(v=None):
                    url_val = str(ed.getText() or "").strip()
                    try:
                        AndroidUtilities.hideKeyboard(ed)
                        sh.dismiss()
                    except Exception:
                        pass
                    try:
                        for old_sp in overlapping:
                            ed_txt.removeSpan(old_sp)
                        if url_val and URLSpanCls is not None:
                            safe_s0 = max(0, min(s0, ed_txt.length()))
                            safe_s1 = max(safe_s0, min(s1, ed_txt.length()))
                            if safe_s0 < safe_s1:
                                ed_txt.setSpan(URLSpanCls(url_val), safe_s0, safe_s1, 33)
                        _highlight_tokens(ed_txt)
                        self._update_message_field(bot_id, msg_id, "source", _editable_to_html(ed_txt))
                    except Exception:
                        pass
                out_l.addView(self._picker_button(ac, self._t('save'), _on_ok), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
                self._picker_show_animated(sh, out_l)
            except Exception:
                pass

        try:
            AMCallback = find_class("android.view.ActionMode$Callback")
            TypefaceSpanCls = find_class("android.text.style.TypefaceSpan")
            if AMCallback is not None:
                FMT_LINK_ID = 9106
                FMT_IDS = {
                    9101: ("fmt_bold", lambda: StyleSpan(Typeface.BOLD)),
                    9102: ("fmt_italic", lambda: StyleSpan(Typeface.ITALIC)),
                    9103: ("fmt_mono", lambda: TypefaceSpanCls("monospace") if TypefaceSpanCls else None),
                    9104: ("fmt_strike", lambda: StrikethroughSpan()),
                    9105: ("fmt_underline", lambda: UnderlineSpan()),
                }
                class _FmtActionMode(dynamic_proxy(AMCallback)):
                    def onCreateActionMode(self_am, mode, menu):
                        try:
                            for mid, (tkey, _) in FMT_IDS.items():
                                menu.add(0, jint(mid), 0, self._t(tkey))
                            menu.add(0, jint(FMT_LINK_ID), 0, self._t('fmt_link'))
                        except Exception:
                            pass
                        return True
                    def onPrepareActionMode(self_am, mode, menu):
                        return False
                    def onActionItemClicked(self_am, mode, item):
                        try:
                            iid = int(item.getItemId())
                            if iid == FMT_LINK_ID:
                                ed_txt = edit.getText()
                                s0 = max(0, int(edit.getSelectionStart()))
                                s1 = max(0, int(edit.getSelectionEnd()))
                                if s0 > s1:
                                    s0, s1 = s1, s0
                                try:
                                    mode.finish()
                                except Exception:
                                    pass
                                if s0 < s1:
                                    run_on_ui_thread(lambda t=ed_txt, a=s0, b=s1: _prompt_link_url(t, a, b))
                                return True
                            if iid in FMT_IDS:
                                ed_txt = edit.getText()
                                s0 = max(0, int(edit.getSelectionStart()))
                                s1 = max(0, int(edit.getSelectionEnd()))
                                if s0 > s1:
                                    s0, s1 = s1, s0
                                if s0 < s1:
                                    sp = FMT_IDS[iid][1]()
                                    if sp is not None:
                                        ed_txt.setSpan(sp, s0, s1, 33)
                                        self._update_message_field(bot_id, msg_id, "source", _editable_to_html(ed_txt))
                                try:
                                    mode.finish()
                                except Exception:
                                    pass
                                return True
                        except Exception:
                            pass
                        return False
                    def onDestroyActionMode(self_am, mode):
                        pass
                edit.setCustomSelectionActionModeCallback(_FmtActionMode())
        except Exception:
            pass

        try:
            _highlight_tokens(edit.getText())
        except Exception:
            pass

        try:
            TW = find_class("android.text.TextWatcher")
            if TW is not None:
                class _InlineTW(dynamic_proxy(TW)):
                    def beforeTextChanged(self, s, start, count, after):
                        pass
                    def onTextChanged(self, s, start, before, count):
                        pass
                    def afterTextChanged(self_tw, s):
                        val_s = s.toString() if s is not None and hasattr(s, "toString") else str(s or "")
                        self._update_message_field(bot_id, msg_id, "text", val_s)
                        html_s = _editable_to_html(s)
                        self._update_message_field(bot_id, msg_id, "source", html_s)
                        _highlight_tokens(s)
                edit.addTextChangedListener(_InlineTW())
        except Exception:
            pass

        def _insert_var_token(token_str):
            try:
                editable = edit.getText()
                if editable is None:
                    return
                start = edit.getSelectionStart() if edit.hasFocus() else editable.length()
                end = edit.getSelectionEnd() if edit.hasFocus() else editable.length()
                if start < 0 or end < 0:
                    start = end = editable.length()
                if start > end:
                    start, end = end, start
                ins = (" " if (start > 0 and not str(editable)[start - 1].isspace()) else "") + token_str
                editable.replace(start, end, ins)
                if edit.hasFocus():
                    edit.setSelection(min(start + len(ins), editable.length()))
            except Exception:
                cur_t = str(edit.getText() or "")
                edit.setText(cur_t + token_str)

        var_pills_cfg = [
            (self._t('var_pill_id'), "{id}"),
            (self._t('var_pill_name'), "{name}"),
            (self._t('var_pill_username'), "{username}"),
            (self._t('var_pill_date'), "{date}"),
            (self._t('var_pill_time'), "{time}"),
            (self._t('var_pill_states'), "{states}"),
            (self._t('var_pill_var'), "{var.name}"),
            (self._t('var_pill_data'), "{data.field}"),
        ]

        try:
            accent = Theme.getColor(Theme.key_windowBackgroundWhiteBlueText4)
        except Exception:
            accent = Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader)

        PillFlowLayoutCls = find_class("com.exteragram.messenger.pillstack.custom.ui.PillFlowLayout")
        PillFlowLPCls = find_class("com.exteragram.messenger.pillstack.custom.ui.PillFlowLayout$LayoutParams")
        ScaleAnimCls = find_class("org.telegram.ui.Components.ScaleStateListAnimator")

        def _collect_bot_vars_and_states():
            b_now = self._get_bot(bot_id) or {}
            v_names = set()
            s_names = set()
            for u_rec in (b_now.get("users") or {}).values():
                if isinstance(u_rec, dict):
                    uv = u_rec.get("vars")
                    if isinstance(uv, dict):
                        for k in uv.keys():
                            if str(k).strip():
                                v_names.add(str(k).strip())
                    for st in (u_rec.get("states") or []):
                        if str(st).strip():
                            s_names.add(str(st).strip())
            def _scan_obj(obj):
                if isinstance(obj, dict):
                    for k, val in obj.items():
                        kl = str(k).lower()
                        if kl in ("var", "var_name", "variable") and isinstance(val, str) and val.strip():
                            v_names.add(val.strip())
                        elif kl in ("state", "state_name", "required_state", "set_state", "remove_state") and isinstance(val, str) and val.strip():
                            s_names.add(val.strip())
                        elif kl == "states" and isinstance(val, list):
                            for sv in val:
                                if isinstance(sv, str) and sv.strip():
                                    s_names.add(sv.strip())
                        else:
                            _scan_obj(val)
                elif isinstance(obj, list):
                    for it in obj:
                        _scan_obj(it)
            def _scan_steps(steps_list):
                for st in (steps_list or []):
                    if not isinstance(st, dict):
                        continue
                    t = str(st.get("type") or "")
                    if t in ("add_state", "remove_state"):
                        sn = str(st.get("state") or "").strip()
                        if sn and sn != "*":
                            s_names.add(sn)
                    elif t in ("set_var", "delete_var"):
                        vn = str(st.get("name") or "").strip()
                        if vn and vn != "*":
                            v_names.add(vn)
                    elif t == "if_else":
                        ct = str(st.get("cond_type") or "")
                        if ct in ("has_state", "not_has_state"):
                            sv = str(st.get("cond_value") or "").strip()
                            if sv:
                                s_names.add(sv)
                        elif ct.startswith("var_"):
                            vk = str(st.get("cond_key") or "").strip()
                            if vk:
                                v_names.add(vk)
                        _scan_steps(st.get("then_steps") or [])
                        _scan_steps(st.get("else_steps") or [])
            for _bv in self._get_bot_vars_list(b_now):
                v_names.add(_bv["name"])
            for _bs in self._get_bot_states_list(b_now):
                s_names.add(_bs)
            for _fn in (b_now.get("functions") or []):
                if isinstance(_fn, dict):
                    _scan_steps(_fn.get("steps") or [])
            _scan_obj(b_now.get("handlers") or {})
            _scan_obj(b_now.get("triggers") or [])
            _scan_obj(b_now.get("messages") or [])
            return sorted(v_names), sorted(s_names)

        def _prompt_manual_token(title_txt, hint_txt, prefix, suffix="}"):
            try:
                fr = get_last_fragment()
                ac = fr.getParentActivity() if fr else None
                if not ac:
                    return
                sh, out_l, _ = self._picker_sheet_container(ac, fr, title_txt, hint_txt, ("UtyaDuck/26", 26))
                ib = LinearLayout(ac)
                ib.setOrientation(LinearLayout.VERTICAL)
                ib.setPadding(dp(14), dp(12), dp(14), dp(12))
                try:
                    ibg = GradientDrawable()
                    ibg.setShape(GradientDrawable.RECTANGLE)
                    ibg.setCornerRadius(dp(20))
                    ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                    ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
                    ib.setBackground(ibg)
                except Exception:
                    pass
                ed = EditTextBoldCursor(ac)
                ed.setHint(hint_txt)
                ed.setSingleLine(True)
                ed.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
                ed.setBackground(None)
                try:
                    ed.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
                    ed.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
                except Exception:
                    pass
                ib.addView(ed, LayoutHelper.createLinear(-1, -2))
                out_l.addView(ib, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
                def _on_ok(v=None):
                    nm = str(ed.getText() or "").strip()
                    try:
                        AndroidUtilities.hideKeyboard(ed)
                        sh.dismiss()
                    except Exception:
                        pass
                    if nm:
                        _insert_var_token(f"{prefix}{nm}{suffix}")
                out_l.addView(self._picker_button(ac, self._t('save'), _on_ok), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
                self._picker_show_animated(sh, out_l)
            except Exception:
                pass

        def _open_var_picker():
            v_list, _ = _collect_bot_vars_and_states()
            if not v_list:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_vars_yet')))
                return
            def _on_sel(idx):
                if 0 <= idx < len(v_list):
                    _insert_var_token(f"{{var.{v_list[idx]}}}")
            self._show_templates_action_sheet(self._t('pick_var_title'), [(vn,) for vn in v_list], _on_sel)

        def _open_col_picker():
            cols_now = list((self._get_bot(bot_id) or {}).get("user_columns") or [])
            if not cols_now:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_cols_yet')))
                return
            def _on_sel(idx):
                if 0 <= idx < len(cols_now):
                    _insert_var_token(f"{{data.{cols_now[idx]}}}")
            self._show_templates_action_sheet(self._t('pick_col_title'), [(cn,) for cn in cols_now], _on_sel)

        def _open_state_picker():
            _, s_list = _collect_bot_vars_and_states()
            if not s_list:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_states_yet')))
                return
            def _on_sel(idx):
                if 0 <= idx < len(s_list):
                    _insert_var_token(f"{{state.{s_list[idx]}}}")
            self._show_templates_action_sheet(self._t('pick_state_title'), [(sn,) for sn in s_list], _on_sel)

        def _make_official_chip(label_txt, tok_str):
            chip = TextView(context)
            chip.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            chip.setGravity(Gravity.CENTER)
            chip.setPadding(dp(8), 0, dp(12), 0)
            chip.setText(str(label_txt))
            chip.setTextColor(accent)
            try:
                rid = getattr(R_tg.drawable, 'msg_add', 0)
                if rid:
                    plus = context.getResources().getDrawable(rid).mutate()
                    plus.setBounds(0, 0, dp(18), dp(18))
                    plus.setColorFilter(accent, PorterDuff.Mode.SRC_IN)
                    chip.setCompoundDrawablesRelative(plus, None, None, None)
                    chip.setCompoundDrawablePadding(dp(4))
            except Exception:
                pass
            try:
                chip.setBackground(Theme.createSimpleSelectorRoundRectDrawable(
                    dp(15), Theme.multAlpha(accent, 0.1), Theme.multAlpha(accent, 0.2)
                ))
            except Exception:
                try:
                    cbg = GradientDrawable()
                    cbg.setCornerRadius(dp(15))
                    cbg.setColor(Theme.multAlpha(accent, 0.1))
                    chip.setBackground(cbg)
                except Exception:
                    pass
            def _on_chip_tap(v, t=tok_str):
                if t == "{var.name}":
                    _open_var_picker()
                elif t == "{data.field}":
                    _open_col_picker()
                elif t == "{states}":
                    _open_state_picker()
                else:
                    _insert_var_token(t)
            chip.setOnClickListener(OnClickListener(_on_chip_tap))
            if ScaleAnimCls is not None:
                try:
                    ScaleAnimCls.apply(chip, 0.05, 1.2)
                except Exception:
                    pass
            return chip

        if PillFlowLayoutCls is not None and PillFlowLPCls is not None:
            chips_view = PillFlowLayoutCls(context, dp(8), dp(8))
            chips_view.setPadding(dp(21), dp(2), dp(21), dp(14))
            for lbl, tok in var_pills_cfg:
                chips_view.addView(_make_official_chip(lbl, tok), PillFlowLPCls(-2, dp(30)))
            container.addView(chips_view, LayoutHelper.createLinear(-1, -2))
        else:
            flow_col = LinearLayout(context)
            flow_col.setOrientation(LinearLayout.VERTICAL)
            flow_col.setPadding(dp(21), dp(2), dp(21), dp(14))
            try:
                max_w = int(AndroidUtilities.displaySize.x) - dp(66)
            except Exception:
                max_w = dp(300)
            cur_row = None
            cur_w = 0
            for lbl, tok in var_pills_cfg:
                ch = _make_official_chip(lbl, tok)
                try:
                    ch.measure(0, 0)
                    cw = int(ch.getMeasuredWidth())
                except Exception:
                    cw = dp(90)
                if cur_row is None or (cur_w > 0 and cur_w + dp(8) + cw > max_w):
                    cur_row = LinearLayout(context)
                    cur_row.setOrientation(LinearLayout.HORIZONTAL)
                    flow_col.addView(cur_row, LayoutHelper.createLinear(-1, -2, 0, 0 if flow_col.getChildCount() == 0 else 8, 0, 0))
                    cur_w = 0
                rm = 0 if cur_w == 0 else 8
                cur_row.addView(ch, LayoutHelper.createLinear(-2, 30, 0, rm, 0, 0, 0))
                cur_w += rm + cw
            container.addView(flow_col, LayoutHelper.createLinear(-1, -2))

        div = View(context)
        try:
            div.setBackgroundColor(Theme.getColor(Theme.key_divider))
        except Exception:
            pass
        container.addView(div, LayoutHelper.createLinear(-1, 1, 21, 0, 0, 0))
        return container
