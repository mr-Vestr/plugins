from ..core.deps import *

class _Bot_Ui_create_bot_controls_view_12Mixin:
    def _create_bot_controls_view(self, context, bot_id):
        dp = AndroidUtilities.dp
        wrap = LinearLayout(context)
        wrap.setOrientation(LinearLayout.VERTICAL)
        wrap.setPadding(0, dp(4), 0, dp(4))
        wrap.setTag("bb_tour_controls")
        running = self._is_bot_running(bot_id)
        if not running:
            btn = self._create_colored_pill_button(
                context, self._t('start_bot'),
                Color.parseColor("#2E9E44"), Color.parseColor("#258538"),
                lambda b=bot_id: self._start_bot(b)
            )
            wrap.addView(btn, LayoutHelper.createLinear(-1, -2))
        else:
            row = LinearLayout(context)
            row.setOrientation(LinearLayout.HORIZONTAL)
            stop_btn = self._create_colored_pill_button(
                context, self._t('stop_short'),
                Color.parseColor("#E53935"), Color.parseColor("#C62828"),
                lambda b=bot_id: self._stop_bot(b)
            )
            row.addView(stop_btn, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, 8, 0))
            try:
                p_base = Theme.getColor(Theme.key_featuredStickers_addButton)
                p_press = Theme.getColor(Theme.key_featuredStickers_addButtonPressed)
            except Exception:
                p_base = Color.parseColor("#33A8E6")
                p_press = Color.parseColor("#298EC4")
            restart_btn = self._create_colored_pill_button(
                context, self._t('restart_short'),
                p_base, p_press,
                lambda b=bot_id: self._restart_bot(b)
            )
            row.addView(restart_btn, LayoutHelper.createLinear(0, -2, 1.0))
            wrap.addView(row, LayoutHelper.createLinear(-1, -2))
        return wrap
