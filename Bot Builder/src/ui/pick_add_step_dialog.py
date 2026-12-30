from ..core.deps import *

class _Bot_Ui_pick_add_step_dialog_30Mixin:
    def _pick_add_step_dialog(self, bot_id, fn_id, path):
        step_types = [
            "send_to_user",
            "forward_to_id",
            "notify_id",
            "if_else",
            "add_state",
            "remove_state",
            "set_var",
            "delete_var",
            "set_cell",
            "delete_cell",
            "write_log",
            "block_user",
            "delay",
            "python_code",
        ]
        opts = [(self._step_type_title(st), "", "", self._step_type_icon(st)) for st in step_types]
        def _on_sel(which):
            st = step_types[which]
            new_step = {"type": st}
            if st == "set_var":
                new_step.update({"name": "", "value": "", "mode": "set", "ttl_hours": 12, "custom_ttl": False})
            elif st == "if_else":
                new_step.update({"cond_type": "has_state", "cond_key": "", "cond_value": "", "then_steps": [], "else_steps": []})
            elif st == "write_log":
                new_step.update({"level": "INFO", "text": ""})
            elif st == "block_user":
                new_step.update({"action": "block", "target_id": ""})
            elif st == "delay":
                new_step.update({"seconds": 1})
            def _upd(b):
                for f in (b.get("functions") or []):
                    if str(f.get("id")) == str(fn_id):
                        st_list = self._get_step_list_by_path(f, path)
                        if st_list is not None:
                            st_list.append(new_step)
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        self._show_templates_action_sheet(self._t('add_step'), opts, _on_sel)
