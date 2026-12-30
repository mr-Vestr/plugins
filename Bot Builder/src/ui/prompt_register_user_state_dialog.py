from ..core.deps import *

class _Bot_Ui_prompt_register_user_state_dialog_65Mixin:
    def _prompt_register_user_state_dialog(self, bot_id, uid_k):
        def _show():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                sh, out_l, _ = self._picker_sheet_container(
                    act, frag,
                    self._t('register_state_btn'),
                    self._t('register_state_hint'),
                    ("UtyaDuck/26", 26)
                )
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
                ed.setHint(self._t('state_name_label'))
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
                    if not nm:
                        return
                    try:
                        AndroidUtilities.hideKeyboard(ed)
                        sh.dismiss()
                    except Exception:
                        pass
                    self._add_user_state(bot_id, uid_k, nm)
                    self._reload_ui()
                out_l.addView(
                    self._picker_button(act, self._t('save'), _on_ok),
                    LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
                )
                self._picker_show_animated(sh, out_l)
            except Exception as pe:
                self._plugin_log("ERROR", f"register state dialog error: {pe}")
        run_on_ui_thread(_show)
