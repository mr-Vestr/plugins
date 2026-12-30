from ..core.deps import *

class _Bot_Ui_pick_message_attachment_dialog_26Mixin:
    def _pick_message_attachment_dialog(self, bot_id, msg_id):
        if not self._open_telegram_chat_attach_alert(bot_id, msg_id):
            run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('pick_file_error')))
