from ..core.deps import *

class _Bot_Ui_show_user_vars_sheet_69Mixin:
    def _show_user_vars_sheet(self, bot_id, uid_k):
        bot = self._get_bot(bot_id) or {}
        u_obj = (bot.get("users") or {}).get(str(uid_k)) or {}
        self._prune_expired_vars(u_obj)
        uv = u_obj.get("vars") or {}
        all_names = [bv["name"] for bv in self._get_bot_vars_list_full(bot)]
        for k in sorted(uv.keys()):
            ks = str(k).strip()
            if ks and ks not in all_names:
                all_names.append(ks)
        if not all_names:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_bot_vars')))
            return
        def _val_of(vn):
            ent = uv.get(vn)
            if isinstance(ent, dict):
                return str(ent.get("value") or "")
            return str(ent or "") if ent is not None else ""
        opts = [(vn, _val_of(vn), "", "msg_edit") for vn in all_names]
        def _on_sel(idx):
            if 0 <= idx < len(all_names):
                vn = all_names[idx]
                cv = _val_of(vn)
                class _OpenEdVarRun(dynamic_proxy(Runnable)):
                    def run(self_r):
                        self._edit_user_var_value_dialog(bot_id, uid_k, vn, cv)
                AndroidUtilities.runOnUIThread(_OpenEdVarRun(), 140)
        self._show_templates_action_sheet(self._t('user_vars_title'), opts, _on_sel)
