from ..core.deps import *

class _Bot_Ui_create_bot_card_view_4Mixin:
    def _create_bot_card_view(self, context, bot):
        dp = AndroidUtilities.dp
        bg_color = Theme.getColor(Theme.key_windowBackgroundWhite)
        card = LinearLayout(context)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setPadding(dp(18), dp(18), dp(18), dp(18))
        try:
            card_bg = GradientDrawable()
            card_bg.setShape(GradientDrawable.RECTANGLE)
            card_bg.setCornerRadius(dp(14))
            card_bg.setColor(bg_color)
            card.setBackground(card_bg)
        except Exception:
            pass
        row = LinearLayout(context)
        row.setOrientation(LinearLayout.HORIZONTAL)
        row.setGravity(Gravity.CENTER_VERTICAL)
        circle = self._create_bot_avatar_view(context, bot, 68)
        row.addView(circle, LayoutHelper.createLinear(68, 68, Gravity.CENTER_VERTICAL, 0, 0, 14, 0))
        col = LinearLayout(context)
        col.setOrientation(LinearLayout.VERTICAL)
        name_tv = TextView(context)
        name_tv.setText(str(bot.get("name") or "Bot"))
        name_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18)
        name_tv.setTypeface(AndroidUtilities.bold())
        name_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        name_tv.setSingleLine(True)
        name_tv.setEllipsize(TextUtils.TruncateAt.END)
        col.addView(name_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 4))
        user_tv = TextView(context)
        uname = bot.get("username") or "unknown"
        user_tv.setText(self._t('username_label', username=uname))
        user_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        user_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        user_tv.setSingleLine(True)
        col.addView(user_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 2))
        running = self._is_bot_running(bot.get("id"))
        st_tv = TextView(context)
        st_text = self._t('status_running') if running else self._t('status_stopped')
        st_tv.setText(self._t('status_label', status=st_text))
        st_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        st_tv.setTextColor(Color.parseColor("#2E9E44") if running else Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        st_tv.setSingleLine(True)
        col.addView(st_tv, LayoutHelper.createLinear(-1, -2))
        row.addView(col, LayoutHelper.createLinear(0, -2, 1.0))
        card.addView(row, LayoutHelper.createLinear(-1, -2))
        return card
