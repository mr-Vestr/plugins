from ..core.deps import *

class _Bot_Ui_show_background_work_prompt_14Mixin:
    def _show_background_work_prompt(self):
        if self._is_ayugram_client():
            return
        try:
            url = "https://t.me/exteraSettings?p=bot_builder&s=plugin_settings:background_work_exteragram"
            opts = [
                (self._t('bg_prompt_open_settings'), "", "", "msg_settings"),
            ]
            def _on_sel(idx):
                if idx == 0:
                    _open_url_in_telegram(url)
            self._show_templates_action_sheet(
                self._t('bg_prompt_title'),
                opts,
                _on_sel,
                subtitle=self._t('bg_prompt_message'),
            )
        except Exception as prompt_error:
            self._plugin_log("WARN", f"Could not show background work prompt: {prompt_error}")
