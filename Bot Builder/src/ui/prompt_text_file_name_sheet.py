from ..core.deps import *

class _Bot_Ui_prompt_text_file_name_sheet_56Mixin:
    def _prompt_text_file_name_sheet(self, target_dir, content):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            dp = AndroidUtilities.dp
            sheet, outer, _ = self._picker_sheet_container(
                act, frag, self._t('text_file_name_title'), self._t('text_file_name_hint'), ("UtyaDuck/26", 26)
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
            edit.setText("file.txt")
            edit.setHint(self._t('text_file_name_hint'))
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

            def on_save_name(v=None):
                fname = os.path.basename(str(edit.getText() or "").strip())
                if not fname:
                    fname = "file.txt"
                try:
                    AndroidUtilities.hideKeyboard(edit)
                    sheet.dismiss()
                except Exception:
                    pass
                try:
                    os.makedirs(target_dir, exist_ok=True)
                    dest = os.path.join(target_dir, fname)
                    with open(dest, "w", encoding="utf-8") as f:
                        f.write(content)
                    run_on_ui_thread(lambda n=fname: BulletinHelper.show_success(self._t('file_added_one', name=n)))
                    self._reload_ui()
                except Exception as e:
                    self._show_error_bulletin(self._t('import_error'), str(e))

            outer.addView(
                self._picker_button(act, self._t('save'), on_save_name),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sheet, outer)
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))
