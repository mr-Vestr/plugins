from ..core.deps import *

class _Bot_Settings_bot_stats_21Mixin:
    def create_bot_stats_submenu(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        running = self._is_bot_running(bot_id)
        runner = self._runners.get(str(bot_id)) or {}
        cur_session = (time.time() - runner["started_at"]) if (running and runner.get("started_at")) else 0
        total_active = float(bot.get("total_active_sec", 0)) + cur_session
        last_started = float(bot.get("last_started_at", 0))
        since_last = self._format_duration(time.time() - last_started) if last_started > 0 else self._t('never')
        users = bot.get("users") or {}
        total_cmds = sum(int(u.get("commands", 0)) for u in users.values())
        total_clicks = sum(int(u.get("clicks", 0)) for u in users.values())
        if ctx:
            items.append(Custom(view=self._create_bot_header_card(ctx, bot)))
            tiles = [
                (self._t('status_tile_label'), self._t('bot_active_yes') if running else self._t('bot_active_no')),
                (self._t('uptime_label'), self._format_duration(total_active)),
                (self._t('total_users'), len(users)),
                (self._t('last_start_label'), since_last),
                (self._t('commands_count'), total_cmds),
                (self._t('clicks_count'), total_clicks),
            ]
            items.append(Custom(view=self._create_stats_tiles_block(ctx, None, tiles)))
            items.append(Divider())
            items.append(Header(text=self._t('data_section_header')))
            items.append(Switch(
                key=f"bb_save_chats_{bot_id}",
                text=self._t('save_chats'),
                icon='msg_discussion',
                default=bool(bot.get("save_chats", False)),
                on_change=lambda val, b=bot_id: self._toggle_bot_save_chats(b, val)
            ))
            if bot.get("bot_type") != "custom_python":
                items.append(Text(
                    text=self._t('manage_user_columns'),
                    icon='msg_edit',
                    create_sub_fragment=lambda b_id=bot_id: self.create_user_columns_submenu(b_id)
                ))
                items.append(Text(
                    text=self._t('stats_btn_vars'),
                    icon='msg_list',
                    create_sub_fragment=lambda b_id=bot_id: self.create_bot_vars_submenu(b_id)
                ))
                items.append(Text(
                    text=self._t('stats_btn_states'),
                    icon='msg_settings',
                    create_sub_fragment=lambda b_id=bot_id: self.create_bot_states_submenu(b_id)
                ))
            items.append(Divider())
            items.append(Header(text=self._t('users_list')))
            items.append(Custom(view=self._create_users_search_bar_view(ctx, bot_id)))
            _vm_lbl = str(self._t('view_mode_table') if self._users_table_mode else self._t('view_mode_cards'))
            _vm_title = _vm_lbl.split(':', 1)[0].strip() if ':' in _vm_lbl else _vm_lbl
            items.append(Text(
                text=_vm_title,
                icon='msg_list',
                on_click=lambda c: self._toggle_users_view_mode()
            ))
            items.append(Divider())
            q = str(getattr(self, '_users_search_query', '') or '').strip().lower()
            filtered_users = {
                k: v for k, v in users.items()
                if not q or q in str(v.get('id', '')).lower() or q in str(v.get('username', '')).lower() or q in str(v.get('name', '')).lower()
            }
            u_cols = list(bot.get("user_columns") or [])
            if self._users_table_mode:
                items.append(Custom(view=self._create_users_table_view(ctx, filtered_users, bot_id=bot_id, user_columns=u_cols)))
            elif not filtered_users:
                items.append(Custom(view=self._create_users_table_view(ctx, filtered_users, bot_id=bot_id, user_columns=u_cols)))
            else:
                _is_cpy = (bot.get("bot_type") == "custom_python")
                for u_idx, (uid_k, u_obj) in enumerate(filtered_users.items()):
                    items.append(Custom(view=self._create_user_card_view(ctx, u_obj, bot_id=bot_id, uid_k=uid_k, is_custom_py=_is_cpy)))
                    if u_idx < len(filtered_users) - 1:
                        items.append(Divider())
        return items
