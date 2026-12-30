from ..core.deps import *

class _Bot_Ui_prompt_import_token_dialog_49Mixin:
    def _prompt_import_token_dialog(self, on_token):
        def _show():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                sh, out_l, _ = self._picker_sheet_container(
                    act, frag,
                    self._t('enter_token_title'),
                    self._t('enter_token_hint'),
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
                ed.setHint("123456789:ABCdef...")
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
                    raw = str(ed.getText() or "").strip()
                    tok = self._sanitize_token(raw)
                    if not tok or ":" not in tok:
                        BulletinHelper.show_error(self._t('token_empty_err'))
                        return
                    try:
                        AndroidUtilities.hideKeyboard(ed)
                        sh.dismiss()
                    except Exception:
                        pass
                    threading.Thread(target=on_token, args=(tok,), daemon=True).start()
                out_l.addView(
                    self._picker_button(act, self._t('import_btn'), _on_ok),
                    LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
                )
                self._picker_show_animated(sh, out_l)
            except Exception as pe:
                self._show_error_bulletin(self._t('import_error'), str(pe))
        run_on_ui_thread(_show)
