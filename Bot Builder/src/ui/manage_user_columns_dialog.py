from ..core.deps import *

class _Bot_Ui_manage_user_columns_dialog_41Mixin:
    def _manage_user_columns_dialog(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        cols = list(bot.get("user_columns") or [])
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, self._t('manage_user_columns'), None, ("UtyaDuck/26", 26)
        )
        add_row = LinearLayout(act)
        add_row.setOrientation(LinearLayout.HORIZONTAL)
        add_row.setGravity(Gravity.CENTER_VERTICAL)
        ibox = LinearLayout(act)
        ibox.setOrientation(LinearLayout.VERTICAL)
        ibox.setPadding(dp(14), dp(10), dp(14), dp(10))
        try:
            ibg = GradientDrawable()
            ibg.setShape(GradientDrawable.RECTANGLE)
            ibg.setCornerRadius(dp(20))
            ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
            ibox.setBackground(ibg)
        except Exception:
            pass
        edit = EditTextBoldCursor(act)
        edit.setHint(self._t('col_name_label'))
        edit.setSingleLine(True)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        edit.setBackground(None)
        try:
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        ibox.addView(edit, LayoutHelper.createLinear(-1, -2))
        add_row.addView(ibox, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL, 0, 0, 8, 0))

        def on_add_col(v=None):
            cname = str(edit.getText() or "").strip()
            if not cname:
                return
            try:
                AndroidUtilities.hideKeyboard(edit)
            except Exception:
                pass
            def _upd(b):
                cl = b.setdefault("user_columns", [])
                if cname not in cl:
                    cl.append(cname)
            self._update_bot(bot_id, _upd)
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._reload_ui()
            run_on_ui_thread(lambda: self._manage_user_columns_dialog(bot_id))

        add_pill = self._create_colored_pill_button(
            act, self._t('add_btn_short'),
            Theme.getColor(Theme.key_featuredStickers_addButton),
            Theme.getColor(Theme.key_featuredStickers_addButtonPressed),
            on_add_col
        )
        add_row.addView(add_pill, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
        outer.addView(add_row, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
        for c_name in cols:
            crow = LinearLayout(act)
            crow.setOrientation(LinearLayout.HORIZONTAL)
            crow.setGravity(Gravity.CENTER_VERTICAL)
            crow.setPadding(dp(16), dp(12), dp(12), dp(12))
            try:
                cbg = GradientDrawable()
                cbg.setShape(GradientDrawable.RECTANGLE)
                cbg.setCornerRadius(dp(14))
                cbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                crow.setBackground(cbg)
            except Exception:
                pass
            ctv = TextView(act)
            ctv.setText(str(c_name))
            ctv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
            ctv.setTypeface(AndroidUtilities.bold())
            try:
                ctv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            except Exception:
                pass
            crow.addView(ctv, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL))
            def on_del_col(cn=c_name):
                def _upd(b):
                    b["user_columns"] = [c for c in (b.get("user_columns") or []) if c != cn]
                    for u in (b.get("users") or {}).values():
                        if isinstance(u.get("data"), dict):
                            u["data"].pop(cn, None)
                self._update_bot(bot_id, _upd)
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                self._reload_ui()
                run_on_ui_thread(lambda: self._manage_user_columns_dialog(bot_id))
            del_tv = TextView(act)
            del_tv.setText("✕")
            del_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
            del_tv.setPadding(dp(10), dp(4), dp(6), dp(4))
            try:
                del_tv.setTextColor(Theme.getColor(Theme.key_text_RedRegular))
            except Exception:
                pass
            del_tv.setOnClickListener(OnClickListener(lambda v, fn=on_del_col: fn()))
            crow.addView(del_tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
            outer.addView(crow, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 8))
        close_btn = self._picker_button(act, self._t('close'), lambda v=None: sheet.dismiss())
        outer.addView(close_btn, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
