from ..core.deps import *

class _Bot_Ui_pick_step_column_sheet_32Mixin:
    def _pick_step_column_sheet(self, bot_id, fn_id, path, idx, field="column"):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        cols = list(bot.get("user_columns") or [])
        if not cols:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_columns_created')))
            return
        opts = [(str(c), "") for c in cols]
        def _on_sel(sel_idx):
            self._update_step_field(bot_id, fn_id, path, idx, field, str(cols[sel_idx]))
            self._reload_ui()
        self._show_templates_action_sheet(self._t('choose_column_label'), opts, _on_sel)
