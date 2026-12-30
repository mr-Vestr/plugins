from ..core.deps import *

class _Bot_Ui_pick_step_state_sheet_39Mixin:
    def _pick_step_state_sheet(self, bot_id, fn_id, path, idx, field="state"):
        bot = self._get_bot(bot_id) or {}
        slist = self._get_bot_states_list(bot)
        if not slist:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_states_created')))
            return
        opts = [(s,) for s in slist]
        def _on_sel(sel_i):
            if 0 <= sel_i < len(slist):
                self._update_step_field(bot_id, fn_id, path, idx, field, slist[sel_i])
                self._reload_ui()
        self._show_templates_action_sheet(self._t('pick_state_title'), opts, _on_sel)
