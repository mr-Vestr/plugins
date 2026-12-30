from ..core.deps import *

class _Bot_Ui_rename_message_attachment_sheet_24Mixin:
    def _rename_message_attachment_sheet(self, bot_id, msg_id, is_photo, idx, fpath):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            fname = os.path.basename(str(fpath))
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
                        bot_now = self._get_bot(bot_id) or {}
                        sandbox_dir = bot_now.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                        files_dir = bot_now.get("files_dir") or os.path.join(sandbox_dir, "files")
                        os.makedirs(files_dir, exist_ok=True)
                        new_path = os.path.join(files_dir, new_n)
                        shutil.copy2(str(fpath), new_path)
                    except Exception as e:
                        self._show_error_bulletin(self._t('import_error'), str(e))
                        return
                    key = "rich_photos" if is_photo else "rich_documents"
                    def _upd(b):
                        for m in (b.get("messages") or []):
                            if str(m.get("id")) == str(msg_id):
                                arr = m.get(key) or []
                                if 0 <= idx < len(arr):
                                    arr[idx] = new_path
                                break
                    self._update_bot(bot_id, _upd)
                    self._reload_ui()
            outer.addView(
                self._picker_button(act, self._t('save'), on_save),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sheet, outer)
        except Exception as re_e:
            self._show_error_bulletin("Rename error", str(re_e))
