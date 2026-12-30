from ..core.deps import *

class _Bot_Ui_create_empty_state_view_2Mixin:
    def _create_empty_state_view(self, context, text_msg, btn_text, on_click_fn, btn2_text=None, on_click2_fn=None, btn3_text=None, on_click3_fn=None):
        dp = AndroidUtilities.dp
        box = LinearLayout(context)
        box.setOrientation(LinearLayout.VERTICAL)
        box.setGravity(Gravity.CENTER)
        box.setPadding(dp(24), dp(36), dp(24), dp(24))
        sticker = BackupImageView(context)
        self.load_sticker_with_fallback(sticker, "UtyaDuck/26", 26, "130_130")
        box.addView(sticker, LayoutHelper.createLinear(130, 130, Gravity.CENTER, 0, 0, 0, 16))
        tv = TextView(context)
        tv.setText(text_msg)
        tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
        tv.setGravity(Gravity.CENTER)
        try:
            tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        except Exception:
            pass
        box.addView(tv, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 20))
        if btn_text and on_click_fn:
            btn = self._picker_button(context, btn_text, lambda *_: on_click_fn())
            box.addView(btn, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 16, 0, 16, 0))
        if btn2_text and on_click2_fn:
            btn2 = self._picker_button(context, btn2_text, lambda *_: on_click2_fn())
            box.addView(btn2, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 16, 10, 16, 0))
        if btn3_text and on_click3_fn:
            btn3 = self._picker_button(context, btn3_text, lambda *_: on_click3_fn())
            box.addView(btn3, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 16, 10, 16, 0))
        return box
