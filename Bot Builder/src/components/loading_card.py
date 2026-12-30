from ..core.deps import *

class _Bot_Ui_create_lush_loading_card_6Mixin:
    def _create_lush_loading_card(self, act, base_loading_txt):
        dp = AndroidUtilities.dp
        loading_box = LinearLayout(act)
        loading_box.setOrientation(LinearLayout.VERTICAL)
        loading_box.setGravity(Gravity.CENTER)
        loading_box.setPadding(dp(18), dp(16), dp(18), dp(16))
        try:
            lbg = GradientDrawable()
            lbg.setShape(GradientDrawable.RECTANGLE)
            lbg.setCornerRadius(dp(20))
            lbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            lbg.setStroke(dp(1.5), Theme.getColor(Theme.key_featuredStickers_addButton))
            loading_box.setBackground(lbg)
        except Exception:
            pass
        loading_row = LinearLayout(act)
        loading_row.setOrientation(LinearLayout.HORIZONTAL)
        loading_row.setGravity(Gravity.CENTER)
        loading_tv = TextView(act)
        loading_tv.setText(str(base_loading_txt).rstrip(".") + "...")
        loading_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            loading_tv.setTypeface(AndroidUtilities.bold())
            loading_tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        except Exception:
            pass
        loading_row.addView(loading_tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
        loading_box.addView(loading_row, LayoutHelper.createLinear(-1, -2))
        pb_bar = ProgressBar(act, None, 16842872)
        try:
            pb_bar.setIndeterminate(True)
            if pb_bar.getIndeterminateDrawable() is not None:
                pb_bar.getIndeterminateDrawable().setColorFilter(Theme.getColor(Theme.key_featuredStickers_addButton), PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        loading_box.addView(pb_bar, LayoutHelper.createLinear(-1, 6, 0, 12, 0, 0))
        return loading_box, loading_tv
