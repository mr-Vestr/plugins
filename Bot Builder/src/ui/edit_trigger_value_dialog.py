from ..core.deps import *

class _Bot_Ui_edit_trigger_value_dialog_16Mixin:
    def _edit_trigger_value_dialog(self, bot_id, h_type, h_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        hs = (bot.get("handlers") or {}).get(h_type, [])
        handler = None
        for h in hs:
            if str(h.get("id")) == str(h_id):
                handler = h
                break
        if not handler:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        trig_keys = {
            "commands": "trigger_command",
            "texts": "trigger_text",
            "callbacks": "trigger_callback",
            "links": "trigger_link",
        }
        title = self._t(trig_keys.get(h_type, "trigger_command"))
        cur_val = str(handler.get("trigger") or "")
        dp = AndroidUtilities.dp
        input_box = LinearLayout(act)
        input_box.setOrientation(LinearLayout.VERTICAL)
        input_box.setPadding(dp(16), dp(12), dp(16), dp(12))
        try:
            ibg = GradientDrawable()
            ibg.setShape(GradientDrawable.RECTANGLE)
            ibg.setCornerRadius(dp(20))
            ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
            input_box.setBackground(ibg)
        except Exception:
            pass
        edit = EditTextBoldCursor(act)
        edit.setText(cur_val)
        edit.setSingleLine(True)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            edit.setBackgroundDrawable(None)
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
            edit.setCursorColor(Theme.getColor(Theme.key_featuredStickers_addButton))
        except Exception:
            pass
        try:
            edit.setSelection(len(cur_val))
        except Exception:
            pass
        input_box.addView(edit, LayoutHelper.createLinear(-1, -2))
        container = LinearLayout(act)
        container.setOrientation(LinearLayout.VERTICAL)
        container.setPadding(dp(24), dp(18), dp(24), dp(4))
        title_tv = TextView(act)
        title_tv.setText(str(title))
        title_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20)
        try:
            title_tv.setTypeface(AndroidUtilities.bold())
            title_tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        except Exception:
            pass
        container.addView(title_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 6))
        if h_type == "texts":
            msg_tv = TextView(act)
            msg_tv.setText(str(self._t('trigger_text_any_hint')))
            msg_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            try:
                msg_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            except Exception:
                pass
            container.addView(msg_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8))
        container.addView(input_box, LayoutHelper.createLinear(-1, -2, 0, 2, 0, 2))
        builder = AlertDialogBuilder(act)
        builder.set_view(container)

        def on_save(d=None, w=None):
            val = str(edit.getText() or "")
            try:
                AndroidUtilities.hideKeyboard(edit)
            except Exception:
                pass
            if d is not None:
                try:
                    d.dismiss()
                except Exception:
                    pass
            self._update_trigger_value(bot_id, h_type, h_id, val)
            self._reload_ui()

        def on_cancel(d=None, w=None):
            try:
                AndroidUtilities.hideKeyboard(edit)
            except Exception:
                pass
            if d is not None:
                try:
                    d.dismiss()
                except Exception:
                    pass

        builder.set_positive_button(self._t('save'), on_save)
        builder.set_negative_button(self._t('cancel'), on_cancel)
        builder.show()
        try:
            class _ShowTrigKbRun(dynamic_proxy(Runnable)):
                def run(self_r):
                    try:
                        edit.requestFocus()
                        AndroidUtilities.showKeyboard(edit)
                    except Exception:
                        pass
            edit.postDelayed(_ShowTrigKbRun(), 150)
        except Exception:
            pass
