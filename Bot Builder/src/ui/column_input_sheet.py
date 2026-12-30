from ..core.deps import *

class _Bot_Ui_show_column_input_sheet_40Mixin:
    def _show_column_input_sheet(self, bot_id, old_name=None):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        title = self._t('rename_column') if old_name else self._t('add_column')
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, title, self._t('enter_column_name'), ("UtyaDuck/26", 26)
        )
        input_box = LinearLayout(act)
        input_box.setOrientation(LinearLayout.VERTICAL)
        input_box.setPadding(dp(16), dp(12), dp(16), dp(12))
        try:
            ibg = GradientDrawable()
            ibg.setShape(GradientDrawable.RECTANGLE)
            ibg.setCornerRadius(dp(20))
            ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
            input_box.setBackground(ibg)
        except Exception:
            pass
        edit = EditTextBoldCursor(act)
        edit.setHint(self._t('col_name_label'))
        if old_name:
            edit.setText(str(old_name))
        edit.setSingleLine(True)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            edit.setBackgroundDrawable(None)
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        input_box.addView(edit, LayoutHelper.createLinear(-1, -2))
        outer.addView(input_box, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))

        def on_save(v=None):
            cname = str(edit.getText() or "").strip()
            if not cname:
                return
            bot_cur = self._get_bot(bot_id)
            cur_cols = list((bot_cur or {}).get("user_columns") or [])
            try:
                AndroidUtilities.hideKeyboard(edit)
                sheet.dismiss()
            except Exception:
                pass
            if any(c.lower() == cname.lower() and c != old_name for c in cur_cols):
                self._show_error_bulletin(self._t('column_already_exists'))
                return
            def _upd(b):
                cl = b.setdefault("user_columns", [])
                if old_name:
                    if old_name in cl:
                        idx = cl.index(old_name)
                        cl[idx] = cname
                    for u in (b.get("users") or {}).values():
                        ud = u.get("data")
                        if isinstance(ud, dict) and old_name in ud:
                            val = ud.pop(old_name)
                            if cname not in ud:
                                ud[cname] = val
                else:
                    if cname not in cl:
                        cl.append(cname)
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        save_btn = self._picker_button(act, self._t('save'), on_save)
        outer.addView(save_btn, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
