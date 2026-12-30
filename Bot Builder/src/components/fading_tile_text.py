from ..core.deps import *

class _Bot_Ui_make_fading_tile_text_58Mixin:
    def _make_fading_tile_text(self, context, text_str, size_dp, color, bold=False):
        dp = AndroidUtilities.dp
        hsv = HorizontalScrollView(context)
        hsv.setHorizontalScrollBarEnabled(False)
        hsv.setHorizontalFadingEdgeEnabled(True)
        hsv.setFadingEdgeLength(dp(16))
        hsv.setFillViewport(True)
        tv = TextView(context)
        tv.setText(str(text_str))
        tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, size_dp)
        if bold:
            tv.setTypeface(AndroidUtilities.bold())
        tv.setTextColor(color)
        tv.setGravity(Gravity.CENTER)
        tv.setSingleLine(True)
        hsv.addView(tv)
        return hsv
