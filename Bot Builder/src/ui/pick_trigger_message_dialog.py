from ..core.deps import *

class _Bot_Ui_pick_trigger_message_dialog_21Mixin:
    def _pick_trigger_message_dialog(self, bot_id, h_type, h_id):
        bot = self._get_bot(bot_id)
        if not (bot and (bot.get("messages") or [])):
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('create_message_first')))
            return
        def _sel(new_mid):
            if not new_mid:
                return
            def _upd(b):
                for h in (b.get("handlers") or {}).get(h_type, []):
                    if str(h.get("id")) == str(h_id):
                        cur = self._get_handler_message_ids(h)
                        cur.append(str(new_mid))
                        h["message_ids"] = cur
                        h["message_id"] = cur[0] if cur else ""
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        self._show_message_picker_sheet(bot_id, None, _sel)
