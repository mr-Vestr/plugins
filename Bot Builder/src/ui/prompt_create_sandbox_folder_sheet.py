from ..core.deps import *

class _Bot_Ui_prompt_create_sandbox_folder_sheet_53Mixin:
    def _prompt_create_sandbox_folder_sheet(self, files_dir):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            dp = AndroidUtilities.dp
            sheet, outer, _ = self._picker_sheet_container(
                act, frag, self._t('create_folder'), self._t('folder_name_hint'), ("UtyaDuck/26", 26)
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
            edit.setHint(self._t('folder_name_hint'))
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

            def on_create(v=None):
                raw_n = str(edit.getText() or "").strip()
                safe_n = os.path.basename(raw_n.replace("\\", "/")).strip()
                try:
                    AndroidUtilities.hideKeyboard(edit)
                    sheet.dismiss()
                except Exception:
                    pass
                if not safe_n:
                    return
                try:
                    os.makedirs(os.path.join(files_dir, safe_n), exist_ok=True)
                    run_on_ui_thread(lambda n=safe_n: BulletinHelper.show_success(self._t('folder_created', name=n)))
                    self._reload_ui()
                except Exception as e:
                    self._show_error_bulletin(self._t('import_error'), str(e))

            outer.addView(
                self._picker_button(act, self._t('create_folder'), on_create),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sheet, outer)
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))
