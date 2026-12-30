from ..core.deps import *

class _Bot_Ui_pick_step_var_sheet_38Mixin:
    def _pick_step_var_sheet(self, bot_id, fn_id, path, idx, field="name"):
        bot = self._get_bot(bot_id) or {}
        vlist = self._get_bot_vars_list(bot)
        if not vlist:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_vars_created')))
            return
        opts = [(v["name"], self._format_var_ttl_label(v["ttl_hours"])) for v in vlist]
        def _on_sel(sel_i):
            if 0 <= sel_i < len(vlist):
                self._update_step_field(bot_id, fn_id, path, idx, field, vlist[sel_i]["name"])
                self._reload_ui()
        self._show_templates_action_sheet(self._t('pick_var_title'), opts, _on_sel)
