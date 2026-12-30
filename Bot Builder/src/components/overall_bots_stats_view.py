from ..core.deps import *

class _Bot_Ui_create_overall_bots_stats_view_72Mixin:
    def _create_overall_bots_stats_view(self, context, bots):
        dp = AndroidUtilities.dp
        card = LinearLayout(context)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setPadding(dp(16), dp(14), dp(16), dp(14))
        try:
            bg = GradientDrawable()
            bg.setShape(GradientDrawable.RECTANGLE)
            bg.setCornerRadius(dp(18))
            bg.setColor(Theme.getColor(Theme.key_windowBackgroundWhite))
            card.setBackground(bg)
        except Exception:
            pass
        htv = TextView(context)
        htv.setText(self._t('overall_stats'))
        htv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
        htv.setTypeface(AndroidUtilities.bold())
        htv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader))
        card.addView(htv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 10))
        total = len(bots)
        active = sum(1 for b in bots if self._is_bot_running(b.get("id")))
        inactive = total - active
        all_users = [u for b in bots for u in (b.get("users") or {}).values()]
        u_total = len(all_users)
        u_inactive = sum(1 for u in all_users if u.get("blocked"))
        u_active = u_total - u_inactive
        all_actions = sum(int(u.get("clicks", 0)) + int(u.get("commands", 0)) for u in all_users)

        def _make_row(pairs, bottom_margin):
            r = LinearLayout(context)
            r.setOrientation(LinearLayout.HORIZONTAL)
            for idx, (lbl, val) in enumerate(pairs):
                tile = LinearLayout(context)
                tile.setOrientation(LinearLayout.VERTICAL)
                tile.setGravity(Gravity.CENTER)
                tile.setPadding(dp(8), dp(8), dp(8), dp(8))
                try:
                    tbg = GradientDrawable()
                    tbg.setShape(GradientDrawable.RECTANGLE)
                    tbg.setCornerRadius(dp(14))
                    tbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                    tile.setBackground(tbg)
                except Exception:
                    pass
                tile.addView(
                    self._make_fading_tile_text(context, val, 16, Theme.getColor(Theme.key_windowBackgroundWhiteBlackText), bold=True),
                    LayoutHelper.createLinear(-1, -2)
                )
                tile.addView(
                    self._make_fading_tile_text(context, lbl, 11, Theme.getColor(Theme.key_windowBackgroundWhiteGrayText), bold=False),
                    LayoutHelper.createLinear(-1, -2)
                )
                rm = 0 if idx == len(pairs) - 1 else 6
                r.addView(tile, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, rm, 0))
            card.addView(r, LayoutHelper.createLinear(-1, -2, 0, 0, 0, bottom_margin))

        _make_row([
            (self._t('total_bots'), total),
            (self._t('active_bots'), active),
            (self._t('inactive_bots'), inactive),
        ], 8)
        _make_row([
            (self._t('total_users'), u_total),
            (self._t('total_actions'), all_actions),
        ], 0)
        return card
