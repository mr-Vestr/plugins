from ..core.deps import *

class _Bot_Ui_create_colored_pill_button_11Mixin:
    def _create_colored_pill_button(self, context, text, base_color, pressed_color, on_click):
        btn = TextView(context)
        btn.setText(text)
        btn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
        btn.setTypeface(AndroidUtilities.bold())
        btn.setGravity(Gravity.CENTER)
        btn.setSingleLine(True)
        btn.setPadding(0, AndroidUtilities.dp(14), 0, AndroidUtilities.dp(14))
        btn.setBackground(Theme.createSimpleSelectorRoundRectDrawable(AndroidUtilities.dp(28), base_color, pressed_color))
        btn.setTextColor(Color.WHITE)
        btn.setOnClickListener(OnClickListener(lambda *_: on_click()))
        self._apply_press_scale(btn)
        return btn
