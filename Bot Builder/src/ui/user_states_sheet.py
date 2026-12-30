from ..core.deps import *

class _Bot_Ui_show_user_states_sheet_66Mixin:
    def _show_user_states_sheet(self, bot_id, uid_k):
        bot = self._get_bot(bot_id) or {}
        u_obj = (bot.get("users") or {}).get(str(uid_k)) or {}
        user_sts = {str(x).strip() for x in (u_obj.get("states") or []) if str(x).strip()}
        all_sts = list(self._get_bot_states_list(bot))
        for s in sorted(user_sts):
            if s not in all_sts:
                all_sts.append(s)
        if not all_sts:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_bot_states')))
            return
        opts = [(s, ("True" if s in user_sts else "False"), "", "msg_settings") for s in all_sts]
        def _on_sel(idx):
            if 0 <= idx < len(all_sts):
                s_name = all_sts[idx]
                if s_name in user_sts:
                    self._confirm_delete_user_state(bot_id, uid_k, s_name)
                else:
                    self._add_user_state(bot_id, uid_k, s_name)
                    self._reload_ui()
        self._show_templates_action_sheet(self._t('user_states_title'), opts, _on_sel)
