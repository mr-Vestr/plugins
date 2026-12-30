from ..core.deps import *

class _Bot_Settings_function_steps_reorder_11Mixin:
    def create_function_steps_reorder_submenu(self, bot_id, fn_id, path=None):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        fn_obj = None
        for f in (bot.get("functions") or []):
            if str(f.get("id")) == str(fn_id):
                fn_obj = f
                break
        if not fn_obj:
            return [Text(text=self._t('nothing_here'))]
        steps = self._get_step_list_by_path(fn_obj, path)
        if not steps:
            return [Text(text=self._t('nothing_here'))]

        def _step_row_title(st_obj, pos_num):
            st_type = str(st_obj.get("type") or "")
            base = self._step_type_title(st_type)
            detail = ""
            if st_type in ("add_state", "remove_state"):
                detail = str(st_obj.get("state") or "").strip()
            elif st_type in ("set_var", "delete_var"):
                detail = str(st_obj.get("name") or "").strip()
            elif st_type in ("set_cell", "delete_cell"):
                detail = str(st_obj.get("column") or "").strip()
            elif st_type in ("forward_to_id", "notify_id"):
                detail = str(st_obj.get("target_id") or "").strip()
            elif st_type == "delay":
                detail = self._t('seconds_short', s=st_obj.get('seconds', 1))
            return f"{base} ({detail})" if detail else base

        items = [Header(text=self._t('operations_order'))]
        step_titles = []
        for s_i, st_obj in enumerate(steps):
            t_str = _step_row_title(st_obj, s_i + 1)
            step_titles.append(t_str)
            items.append(Text(
                text=t_str,
                icon=self._step_type_icon(st_obj.get("type", "")),
            ))
        items.append(Divider(text=self._t('drag_to_reorder_hint')))
        self._pending_reorder_info = {
            "bot_id": bot_id,
            "h_type": None,
            "h_id": None,
            "fn_id": fn_id,
            "step_path": path,
            "mids": [str(i) for i in range(len(steps))],
            "msg_titles": step_titles,
            "fids": [],
            "proc_titles": [],
        }
        return items
