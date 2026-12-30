from ..core.deps import *

class _Bot_Ui_show_lib_input_sheet_51Mixin:
    def _show_lib_input_sheet(self, title, subtitle, initial_val, hint, btn_label, empty_err_key, on_submit):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            dp = AndroidUtilities.dp
            sh, out_l, _ = self._picker_sheet_container(
                act, frag, title, subtitle, ("UtyaDuck/26", 26)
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
            ed.setHint(str(hint or ""))
            if initial_val:
                ed.setText(str(initial_val))
                try:
                    ed.setSelection(len(str(initial_val)))
                except Exception:
                    pass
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
                val = str(ed.getText() or "").strip()
                if not val:
                    BulletinHelper.show_error(self._t(empty_err_key))
                    return
                try:
                    AndroidUtilities.hideKeyboard(ed)
                    sh.dismiss()
                except Exception:
                    pass
                on_submit(val)
            out_l.addView(
                self._picker_button(act, btn_label, _on_ok),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sh, out_l)
        except Exception as pe:
            self._show_error_bulletin(self._t('import_error'), str(pe))
