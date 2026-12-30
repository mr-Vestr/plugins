from ..core.deps import *

class _Bot_Ui_prompt_add_user_var_dialog_67Mixin:
    def _prompt_add_user_var_dialog(self, bot_id, uid_k):
        def _show():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                sh, out_l, _ = self._picker_sheet_container(
                    act, frag,
                    self._t('register_var_title'),
                    "",
                    ("UtyaDuck/26", 26)
                )
                def _make_box(hint_txt):
                    ib = LinearLayout(act)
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
                    ed = EditTextBoldCursor(act)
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
                    return ib, ed
                ib_n, ed_n = _make_box(self._t('register_var_name_hint'))
                ib_v, ed_v = _make_box(self._t('register_var_val_hint'))
                out_l.addView(ib_n, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 10))
                out_l.addView(ib_v, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
                def _on_ok(v=None):
                    nm = str(ed_n.getText() or "").strip()
                    val = str(ed_v.getText() or "")
                    if not nm:
                        return
                    try:
                        AndroidUtilities.hideKeyboard(ed_n)
                        sh.dismiss()
                    except Exception:
                        pass
                    self._set_user_var(bot_id, uid_k, nm, val, mode="set", ttl_hours=0)
                    self._reload_ui()
                out_l.addView(
                    self._picker_button(act, self._t('save'), _on_ok),
                    LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
                )
                self._picker_show_animated(sh, out_l)
            except Exception as pe:
                self._plugin_log("ERROR", f"add var dialog error: {pe}")
        run_on_ui_thread(_show)
