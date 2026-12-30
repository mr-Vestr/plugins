from ..core.deps import *

class _Bot_Ui_edit_user_var_value_dialog_68Mixin:
    def _edit_user_var_value_dialog(self, bot_id, uid_k, var_name, cur_val=""):
        def _show():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                bot = self._get_bot(bot_id) or {}
                u_obj = (bot.get("users") or {}).get(str(uid_k)) or {}
                u_title = str(u_obj.get("name") or u_obj.get("id") or uid_k)
                sheet, outer, _ = self._picker_sheet_container(act, frag, str(var_name), u_title, ("UtyaDuck/26", 26))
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
                edit.setText(str(cur_val or ""))
                edit.setHint(self._t('var_value_label'))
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
                def _on_save(v=None):
                    nv = str(edit.getText() or "")
                    try:
                        AndroidUtilities.hideKeyboard(edit)
                        sheet.dismiss()
                    except Exception:
                        pass
                    ttl_h = 0.0
                    for bv in self._get_bot_vars_list_full(self._get_bot(bot_id) or {}):
                        if bv["name"] == var_name:
                            ttl_h = float(bv.get("ttl_hours", 0) or 0)
                            break
                    self._set_user_var(bot_id, uid_k, var_name, nv, mode="set", ttl_hours=ttl_h)
                    self._reload_ui()
                def _on_clear(v=None):
                    try:
                        AndroidUtilities.hideKeyboard(edit)
                        sheet.dismiss()
                    except Exception:
                        pass
                    self._delete_user_var(bot_id, uid_k, var_name)
                    self._reload_ui()
                btn_row = LinearLayout(act)
                btn_row.setOrientation(LinearLayout.HORIZONTAL)
                try:
                    s_base = Theme.getColor(Theme.key_featuredStickers_addButton)
                    s_press = Theme.getColor(Theme.key_featuredStickers_addButtonPressed)
                except Exception:
                    s_base = Color.parseColor("#33A8E6")
                    s_press = Color.parseColor("#298EC4")
                save_pill = self._create_colored_pill_button(act, self._t('save'), s_base, s_press, _on_save)
                del_pill = self._create_colored_pill_button(
                    act, self._t('clear_cell'),
                    Color.parseColor("#E53935"), Color.parseColor("#C62828"),
                    _on_clear
                )
                btn_row.addView(save_pill, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, 6, 0))
                btn_row.addView(del_pill, LayoutHelper.createLinear(0, -2, 1.0, 6, 0, 0, 0))
                outer.addView(btn_row, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
                self._picker_show_animated(sheet, outer)
            except Exception as pe:
                self._plugin_log("ERROR", f"edit user var dialog error: {pe}")
        run_on_ui_thread(_show)
