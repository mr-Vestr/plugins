from ..core.deps import *

class _Bot_Ui_pick_broadcast_message_dialog_61Mixin:
    def _pick_broadcast_message_dialog(self, bot_id, bc_id):
        bot = self._get_bot(bot_id)
        if not (bot and (bot.get("messages") or [])):
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('create_message_first')))
            return
        def _sel(new_mid):
            if not new_mid:
                return
            def _upd(b):
                for item in (b.get("broadcasts") or []):
                    if str(item.get("id")) == str(bc_id):
                        cur = self._get_broadcast_message_ids(item)
                        cur.append(str(new_mid))
                        item["message_ids"] = cur
                        item["message_id"] = cur[0] if cur else ""
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        self._show_message_picker_sheet(bot_id, None, _sel)
