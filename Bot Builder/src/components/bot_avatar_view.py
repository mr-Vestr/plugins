from ..core.deps import *

class _Bot_Ui_create_bot_avatar_view_3Mixin:
    def _create_bot_avatar_view(self, context, bot, size_dp=64):
        dp = AndroidUtilities.dp
        circle = FrameLayout(context)
        bg = GradientDrawable()
        bg.setShape(GradientDrawable.OVAL)
        try:
            accent = Theme.getColor(Theme.key_featuredStickers_addButton)
        except Exception:
            accent = 0xFF33A8E6
        bg.setColor(accent)
        circle.setBackground(bg)
        avatar_path = bot.get("avatar_path") or ""
        loaded = False
        if avatar_path and os.path.exists(avatar_path):
            try:
                bmp = BitmapFactory.decodeFile(avatar_path)
                if bmp is not None:
                    iv = ImageView(context)
                    iv.setImageBitmap(bmp)
                    iv.setScaleType(ImageView.ScaleType.CENTER_CROP)
                    try:
                        ov = GradientDrawable()
                        ov.setShape(GradientDrawable.OVAL)
                        ov.setColor(Color.TRANSPARENT)
                        iv.setBackground(ov)
                        iv.setClipToOutline(True)
                    except Exception:
                        pass
                    circle.addView(iv, LayoutHelper.createFrame(size_dp, size_dp, Gravity.CENTER))
                    loaded = True
            except Exception:
                pass
        if not loaded:
            iv = ImageView(context)
            try:
                iv.setImageResource(getattr(R_tg.drawable, 'msg_bot', 0))
                iv.setColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN)
            except Exception:
                pass
            iv.setPadding(dp(16), dp(16), dp(16), dp(16))
            circle.addView(iv, LayoutHelper.createFrame(size_dp, size_dp, Gravity.CENTER))
        return circle
