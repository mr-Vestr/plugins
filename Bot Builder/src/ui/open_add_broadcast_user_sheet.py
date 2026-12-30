from ..core.deps import *

class _Bot_Ui_open_add_broadcast_user_sheet_63Mixin:
    def _open_add_broadcast_user_sheet(self, bot_id, bc_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        bc = next((x for x in (bot.get("broadcasts") or []) if str(x.get("id")) == str(bc_id)), None)
        if not bc:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        users = bot.get("users") or {}
        cur_list = [str(x) for x in (bc.get("target_ids") or []) if str(x).strip()]
        cur_set = set(cur_list)
        selected = set()
        sheet, outer, _ = self._picker_sheet_container(act, frag, self._t('broadcast_add_user'), None, None)
        search_wrap = LinearLayout(act)
        search_wrap.setOrientation(LinearLayout.HORIZONTAL)
        search_wrap.setGravity(Gravity.CENTER_VERTICAL)
        search_wrap.setPadding(dp(14), dp(4), dp(10), dp(4))
        try:
            sbg = GradientDrawable()
            sbg.setShape(GradientDrawable.RECTANGLE)
            sbg.setCornerRadius(dp(20))
            sbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            sbg.setStroke(dp(1.5), Theme.getColor(Theme.key_featuredStickers_addButton))
            search_wrap.setBackground(sbg)
        except Exception:
            pass
        s_icon = ImageView(act)
        try:
            s_icon.setImageResource(getattr(R_tg.drawable, 'msg_search', 0))
            s_icon.setColorFilter(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText), PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        search_wrap.addView(s_icon, LayoutHelper.createLinear(20, 20, Gravity.CENTER_VERTICAL, 0, 0, 8, 0))
        s_edit = EditTextBoldCursor(act)
        s_edit.setHint(self._t('broadcast_search_users_hint'))
        s_edit.setSingleLine(True)
        s_edit.setHorizontallyScrolling(True)
        s_edit.setHorizontalFadingEdgeEnabled(True)
        s_edit.setFadingEdgeLength(dp(20))
        s_edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        s_edit.setBackground(None)
        try:
            s_edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            s_edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        search_wrap.addView(s_edit, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL))
        outer.addView(search_wrap, LayoutHelper.createLinear(-1, 42, 16, 0, 16, 8))
        items_list = LinearLayout(act)
        items_list.setOrientation(LinearLayout.VERTICAL)
        user_entries = [
            (uk, uo) for uk, uo in users.items()
            if str((uo or {}).get("id") or uk) not in cur_set
        ]
        row_records = []
        if not user_entries:
            empty_tv = TextView(act)
            empty_tv.setText(self._t('broadcast_all_users_added') if users else self._t('broadcast_no_bot_users'))
            empty_tv.setGravity(Gravity.CENTER)
            empty_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            try:
                empty_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            except Exception:
                pass
            empty_tv.setPadding(dp(12), dp(16), dp(12), dp(16))
            items_list.addView(empty_tv, LayoutHelper.createLinear(-1, -2))
        else:
            for pos, (uid_k, u_obj) in enumerate(user_entries):
                uid_s = str(u_obj.get("id") or uid_k)
                u_name = str(u_obj.get("name") or uid_s)
                u_un = str(u_obj.get("username") or "")
                title = f"{u_name} (@{u_un})" if u_un else u_name
                sub = f"ID: {uid_s}"
                def on_toggled(val, u_id=uid_s):
                    if val:
                        selected.add(u_id)
                    else:
                        selected.discard(u_id)
                row, _ = self._picker_row(act, "", title, uid_s in selected, on_toggled, bold_text=False, subtitle=sub)
                items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 6 if pos < len(user_entries) - 1 else 0))
                row_records.append((row, f"{u_name} {u_un} {uid_s}".lower()))
        try:
            TW = find_class("android.text.TextWatcher")
            if TW is not None and row_records:
                class _SheetSearchTW(dynamic_proxy(TW)):
                    def beforeTextChanged(self_tw, s, start, count, after):
                        pass
                    def onTextChanged(self_tw, s, start, before, count):
                        pass
                    def afterTextChanged(self_tw, s):
                        q = (s.toString() if s is not None and hasattr(s, "toString") else str(s or "")).strip().lower()
                        for r_view, hay in row_records:
                            r_view.setVisibility(View.VISIBLE if (not q or q in hay) else View.GONE)
                s_edit.addTextChangedListener(_SheetSearchTW())
        except Exception:
            pass
        dark_container, dark_lp = self._picker_scrolled_list(act, items_list, max(1, len(user_entries)), max_height_dp=320, wrap=True)
        outer.addView(dark_container, dark_lp)

        def on_save(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
            new_list = list(cur_list)
            for x in sorted(selected):
                if x not in cur_set:
                    new_list.append(x)
                    cur_set.add(x)
            self._update_broadcast_field(bot_id, bc_id, "target_ids", new_list, reload_ui=True)

        def on_add_by_id():
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._enter_broadcast_ids_dialog(bot_id, bc_id)

        add_id_pill = self._picker_icon_pill(act, 'msg_contacts', self._t('broadcast_add_by_id'), on_add_by_id)
        options_wrap, _ = self._picker_options_row(act, [add_id_pill])
        outer.addView(options_wrap, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, dp(4), PICKER_BUTTON_PAD_H, dp(2)))
        outer.addView(self._picker_button(act, self._t('save'), on_save), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
