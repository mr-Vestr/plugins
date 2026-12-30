from ..core.deps import *

class _Bot_Settings_bot_settings_2Mixin:
    def create_bot_settings_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return [Text(text=self._t('nothing_here'))]
        if bot.get("token") and (not bot.get("username") or not bot.get("avatar_path") or not bot.get("description")):
            if not hasattr(self, "_enriched_bot_ids"):
                self._enriched_bot_ids = set()
            if str(bot_id) not in self._enriched_bot_ids:
                self._enriched_bot_ids.add(str(bot_id))
                def _bg_enrich():
                    try:
                        b_copy = dict(bot)
                        self._enrich_bot_from_token(bot.get("token"), bot_id, b_copy)
                        def _apply(b):
                            for k in ("tg_id", "name", "username", "description", "avatar_path"):
                                if b_copy.get(k):
                                    b[k] = b_copy[k]
                            if not b.get("created_at"):
                                b["created_at"] = time.time()
                        self._update_bot(bot_id, _apply)
                        self._reload_ui()
                    except Exception:
                        pass
                threading.Thread(target=_bg_enrich, daemon=True).start()
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if ctx:
            items.append(Custom(view=self._create_bot_header_card(ctx, bot, show_side_buttons=True)))
        items.append(Divider())
        items.append(Header(text=self._t('main_section')))
        if bot.get("bot_type") == "custom_python":
            items.append(Text(
                text=self._t('source_code_menu'),
                icon='msg_edit',
                on_click=lambda c, b_id=bot_id: self._show_custom_bot_code_editor_sheet(b_id)
            ))
            items.append(Text(
                text=self._t('libraries_menu'),
                icon='msg_folders',
                create_sub_fragment=lambda b_id=bot_id: self.create_custom_bot_libraries_submenu(b_id)
            ))
            items.append(Text(
                text=self._t('bot_files_and_db'),
                icon='msg_sendfile',
                create_sub_fragment=lambda b_id=bot_id: self.create_custom_bot_files_submenu(b_id)
            ))
            items.append(Divider())
            items.append(Header(text=self._t('other')))
            items.append(Text(
                text=self._t('log_file'),
                icon='msg_info',
                on_click=lambda c, b_id=bot_id: self._open_bot_log(b_id)
            ))
            items.append(Text(
                text=self._t('export_bot'),
                icon='msg_unarchive',
                on_click=lambda c, b_id=bot_id: self._export_bot(b_id)
            ))
            items.append(Text(
                text=self._t('delete_bot'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b_id=bot_id: self._confirm_delete_bot(b_id)
            ))
        else:
            items.append(Text(
                text=self._t('triggers_menu'),
                icon='msg_bot',
                create_sub_fragment=lambda b_id=bot_id: self.create_triggers_submenu(b_id)
            ))
            items.append(Text(
                text=self._t('messages_menu'),
                icon='msg_edit',
                create_sub_fragment=lambda b_id=bot_id: self.create_messages_submenu(b_id)
            ))
            items.append(Text(
                text=self._t('processors_menu'),
                icon='msg_settings',
                create_sub_fragment=lambda b_id=bot_id: self.create_functions_submenu(b_id)
            ))
            items.append(Text(
                text=self._t('broadcasts_menu'),
                icon='msg_send',
                create_sub_fragment=lambda b_id=bot_id: self.create_broadcasts_submenu(b_id)
            ))
            items.append(Divider())
            items.append(Header(text=self._t('other')))
            items.append(Text(
                text=self._t('log_file'),
                icon='msg_info',
                on_click=lambda c, b_id=bot_id: self._open_bot_log(b_id)
            ))
            items.append(Text(
                text=self._t('export_bot'),
                icon='msg_unarchive',
                on_click=lambda c, b_id=bot_id: self._export_bot(b_id)
            ))
            items.append(Text(
                text=self._t('delete_bot'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b_id=bot_id: self._confirm_delete_bot(b_id)
            ))
        return items
