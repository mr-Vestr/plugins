from ..core.deps import *

class _Bot_Ui_make_circle_icon_btn_5Mixin:
    def _make_circle_icon_btn(self, context, icon_name, on_click):
        dp = AndroidUtilities.dp
        btn = FrameLayout(context)
        bg = GradientDrawable()
        bg.setShape(GradientDrawable.OVAL)
        try:
            acc = Theme.getColor(Theme.key_featuredStickers_addButton)
            bg.setColor((acc & 0x00FFFFFF) | 0x24000000)
        except Exception:
            bg.setColor(0x2433A8E6)
        btn.setBackground(bg)
        iv = ImageView(context)
        try:
            iv.setImageResource(getattr(R_tg.drawable, icon_name, 0))
            iv.setColorFilter(Theme.getColor(Theme.key_featuredStickers_addButton), PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        iv.setScaleType(ImageView.ScaleType.CENTER_INSIDE)
        btn.addView(iv, LayoutHelper.createFrame(24, 24, Gravity.CENTER))
        btn.setClickable(True)
        btn.setFocusable(True)
        btn.setOnClickListener(OnClickListener(lambda *_: on_click()))
        self._apply_press_scale(btn)
        return btn
