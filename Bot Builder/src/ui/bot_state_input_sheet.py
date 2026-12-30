from ..core.deps import *

class _Bot_Ui_show_bot_state_input_sheet_37Mixin:
    def _show_bot_state_input_sheet(self, bot_id, old_name=None):
        def _show():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                title = self._t('rename_btn') if old_name else self._t('add_state_btn')
                sh, out_l, _ = self._picker_sheet_container(act, frag, title, None, ("UtyaDuck/26", 26))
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
                ed.setText(str(old_name or ""))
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
                    def _upd(b):
                        slist = self._get_bot_states_list(b)
                        if old_name and old_name in slist:
                            slist = [nm if x == old_name else x for x in slist]
                        elif nm not in slist:
                            slist.append(nm)
                        b["bot_states"] = slist
                    self._update_bot(bot_id, _upd)
                    self._reload_ui()
                out_l.addView(
                    self._picker_button(act, self._t('save'), _on_ok),
                    LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
                )
                self._picker_show_animated(sh, out_l)
            except Exception as pe:
                self._plugin_log("ERROR", f"bot state input sheet error: {pe}")
        run_on_ui_thread(_show)
