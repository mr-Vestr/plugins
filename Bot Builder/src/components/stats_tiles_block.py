from ..core.deps import *

class _Bot_Ui_create_stats_tiles_block_59Mixin:
    def _create_stats_tiles_block(self, context, title, tiles):
        dp = AndroidUtilities.dp
        card = LinearLayout(context)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setPadding(dp(16), dp(16), dp(16), dp(16))
        try:
            bg = GradientDrawable()
            bg.setShape(GradientDrawable.RECTANGLE)
            bg.setCornerRadius(dp(18))
            bg.setColor(Theme.getColor(Theme.key_windowBackgroundWhite))
            card.setBackground(bg)
        except Exception:
            pass
        if title:
            htv = TextView(context)
            htv.setText(title)
            htv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
            htv.setTypeface(AndroidUtilities.bold())
            htv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader))
            card.addView(htv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 12))
        row_layout = None
        for idx, (label, value) in enumerate(tiles):
            if idx % 2 == 0:
                row_layout = LinearLayout(context)
                row_layout.setOrientation(LinearLayout.HORIZONTAL)
                card.addView(row_layout, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8 if idx + 2 < len(tiles) else 0))
            tile = LinearLayout(context)
            tile.setOrientation(LinearLayout.VERTICAL)
            tile.setGravity(Gravity.CENTER)
            tile.setPadding(dp(12), dp(10), dp(12), dp(10))
            try:
                tbg = GradientDrawable()
                tbg.setShape(GradientDrawable.RECTANGLE)
                tbg.setCornerRadius(dp(14))
                tbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                tile.setBackground(tbg)
            except Exception:
                pass
            tile.addView(
                self._make_fading_tile_text(context, value, 18, Theme.getColor(Theme.key_windowBackgroundWhiteBlackText), bold=True),
                LayoutHelper.createLinear(-1, -2)
            )
            tile.addView(
                self._make_fading_tile_text(context, label, 12, Theme.getColor(Theme.key_windowBackgroundWhiteGrayText), bold=False),
                LayoutHelper.createLinear(-1, -2)
            )
            is_solo_last = (idx == len(tiles) - 1 and idx % 2 == 0)
            r_margin = 0 if (idx % 2 == 1 or is_solo_last) else 8
            row_layout.addView(tile, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, r_margin, 0))
        return card
