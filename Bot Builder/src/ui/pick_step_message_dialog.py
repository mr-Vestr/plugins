from ..core.deps import *

class _Bot_Ui_pick_step_message_dialog_33Mixin:
    def _pick_step_message_dialog(self, bot_id, fn_id, path, idx):
        bot = self._get_bot(bot_id)
        if not (bot and (bot.get("messages") or [])):
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('create_message_first')))
            return
        def _sel(new_mid):
            if not new_mid:
                return
            self._update_step_field(bot_id, fn_id, path, idx, "message_id", new_mid)
            self._reload_ui()
        self._show_message_picker_sheet(bot_id, None, _sel)
