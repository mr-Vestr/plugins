from ..core.deps import *

class _Bot_Ui_pick_step_cond_type_sheet_29Mixin:
    def _pick_step_cond_type_sheet(self, bot_id, fn_id, path, idx, cond_types):
        _cond_icons = {
            "has_state": "msg_add",
            "not_has_state": "msg_delete",
            "var_eq": "msg_edit",
            "var_neq": "msg_replace",
            "var_contains": "msg_search",
            "var_gt": "msg_stats",
            "var_lt": "msg_stats",
            "var_empty": "msg_archive",
            "cell_eq": "msg_list",
            "cell_neq": "msg_folders",
            "cell_contains": "msg_info",
            "cell_gt": "msg_online",
            "cell_lt": "msg_online",
            "cell_empty": "msg_unarchive",
            "text_eq": "msg_photo_text2",
            "text_neq": "msg_replace",
            "text_contains": "msg_copy",
            "text_not_contains": "msg_delete",
            "text_starts_with": "msg_arrow_forward",
            "text_ends_with": "msg_arrow_back",
            "text_empty": "msg_archive",
            "user_id_eq": "msg_contacts",
            "user_id_neq": "msg_contacts",
            "user_id_in": "msg_groups",
            "chat_id_eq": "msg_discussion",
            "chat_id_neq": "msg_discussion",
            "first_name_eq": "msg_openprofile",
            "first_name_contains": "msg_openprofile",
            "last_name_eq": "msg_openprofile",
            "last_name_contains": "msg_openprofile",
            "full_name_contains": "msg_openprofile",
            "username_eq": "msg_mention",
            "username_contains": "msg_mention",
            "has_username": "msg_mention",
            "no_username": "msg_mention",
            "lang_eq": "msg_translate",
            "lang_neq": "msg_translate",
            "is_premium": "menu_feature_premium",
            "not_premium": "menu_feature_premium",
            "is_bot": "msg_bot",
            "not_bot": "msg_openprofile",
        }
        opts = [(self._t(c[1]), "", "", _cond_icons.get(c[0], "msg_settings")) for c in cond_types]
        def _on_sel(sel_i):
            if 0 <= sel_i < len(cond_types):
                self._update_step_cond_type(bot_id, fn_id, path, idx, cond_types[sel_i][0])
        self._show_templates_action_sheet(self._t('cond_type_label'), opts, _on_sel)
