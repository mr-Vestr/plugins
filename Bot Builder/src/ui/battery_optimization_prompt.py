from ..core.deps import *

class _Bot_Ui_show_battery_optimization_prompt_13Mixin:
    def _show_battery_optimization_prompt(self):
        try:
            opts = [
                (self._t('bg_battery_enable_btn'), "", "", "msg_settings"),
            ]
            def _on_sel(idx):
                if idx == 0:
                    self._request_ignore_battery_optimizations()
            self._show_templates_action_sheet(
                self._t('bg_battery_title'),
                opts,
                _on_sel,
                subtitle=self._t('bg_battery_message'),
            )
        except Exception:
            pass
