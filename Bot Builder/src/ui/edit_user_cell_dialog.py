from ..core.deps import *

class _Bot_Ui_edit_user_cell_dialog_42Mixin:
    def _edit_user_cell_dialog(self, bot_id, uid_key, col_name):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        u = (bot.get("users") or {}).get(str(uid_key)) or {}
        cur_val = str((u.get("data") or {}).get(col_name) or "")
        u_title = str(u.get("name") or u.get("id") or uid_key)
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, self._t('edit_cell_title', col=col_name), u_title, ("UtyaDuck/26", 26)
        )
        ibox = LinearLayout(act)
        ibox.setOrientation(LinearLayout.VERTICAL)
        ibox.setPadding(dp(14), dp(12), dp(14), dp(12))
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
        edit.setText(cur_val)
        edit.setHint(self._t('cell_value_label'))
        edit.setSingleLine(True)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        edit.setBackground(None)
        try:
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        ibox.addView(edit, LayoutHelper.createLinear(-1, -2))
        outer.addView(ibox, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))

        def on_save(v=None):
            nv = str(edit.getText() or "")
            try:
                AndroidUtilities.hideKeyboard(edit)
                sheet.dismiss()
            except Exception:
                pass
            self._set_user_cell(bot_id, uid_key, col_name, nv)
            self._reload_ui()

        def on_clear(v=None):
            try:
                AndroidUtilities.hideKeyboard(edit)
                sheet.dismiss()
            except Exception:
                pass
            self._delete_user_cell(bot_id, uid_key, col_name)
            self._reload_ui()

        btn_row = LinearLayout(act)
        btn_row.setOrientation(LinearLayout.HORIZONTAL)
        try:
            s_base = Theme.getColor(Theme.key_featuredStickers_addButton)
            s_press = Theme.getColor(Theme.key_featuredStickers_addButtonPressed)
        except Exception:
            s_base = Color.parseColor("#33A8E6")
            s_press = Color.parseColor("#298EC4")
        save_pill = self._create_colored_pill_button(act, self._t('save'), s_base, s_press, on_save)
        del_pill = self._create_colored_pill_button(
            act, self._t('clear_cell'),
            Color.parseColor("#E53935"), Color.parseColor("#C62828"),
            on_clear
        )
        btn_row.addView(save_pill, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, 6, 0))
        btn_row.addView(del_pill, LayoutHelper.createLinear(0, -2, 1.0, 6, 0, 0, 0))
        outer.addView(btn_row, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
