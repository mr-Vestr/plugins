from ..core.deps import *

class _Bot_Ui_rename_sandbox_file_sheet_57Mixin:
    def _rename_sandbox_file_sheet(self, fname, fpath):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            dp = AndroidUtilities.dp
            sheet, outer, _ = self._picker_sheet_container(
                act, frag, self._t('rename_file'), fname, ("UtyaDuck/26", 26)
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
            edit.setText(fname)
            edit.setHint(self._t('rename_file'))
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
                new_n = os.path.basename(str(edit.getText() or "").strip())
                try:
                    AndroidUtilities.hideKeyboard(edit)
                    sheet.dismiss()
                except Exception:
                    pass
                if new_n and new_n != fname:
                    try:
                        os.rename(fpath, os.path.join(os.path.dirname(fpath), new_n))
                        self._reload_ui()
                    except Exception as e:
                        self._show_error_bulletin(self._t('import_error'), str(e))
            outer.addView(
                self._picker_button(act, self._t('save'), on_save),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sheet, outer)
        except Exception as re_e:
            self._show_error_bulletin("Rename error", str(re_e))
