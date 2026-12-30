from ..core.deps import *

class _Bot_Settings_plugin_settings_22Mixin:
    def create_plugin_settings_submenu(self):
        def _restart_prompt():
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(
                self._t('restart_required'),
                getattr(R_tg.raw, 'chats_infotip', 0),
                self._t('restart_button'),
                lambda: threading.Thread(target=self._kill_process, daemon=True).start(),
                None
            ))
        items = [
            Header(text=self._t('triggers')),
            Switch(
                key='show_settings_menu_button',
                text=self._t('settings_menu_button'),
                subtext=self._t('settings_menu_button_sub'),
                default=self.get_setting('show_settings_menu_button', True),
                on_change=lambda v: (self.set_setting('show_settings_menu_button', v), _restart_prompt())[-1],
                link_alias='settings_menu_button'
            ),
            Switch(
                key='show_main_plugins_menu_button',
                text=self._t('main_plugins_menu_button'),
                subtext=self._t('main_plugins_menu_button_sub'),
                default=self.get_setting('show_main_plugins_menu_button', False),
                on_change=lambda v: (self.set_setting('show_main_plugins_menu_button', v), run_on_ui_thread(self._update_main_plugins_menu), _restart_prompt())[-1],
                link_alias='main_plugins_menu_button'
            ),
        ]
        if self._is_ayugram_client():
            items.append(Divider())
            items.append(Header(text=self._t('background_work_section')))
            items.append(Text(
                text=self._t('background_work_ayugram'),
                on_click=lambda ctx: _open_url_in_telegram("https://t.me/ayuSettings?s=keepAliveService")
            ))
            def _on_ayu_notif_toggle(val):
                self.set_setting('background_work_ayugram_notifications', bool(val), reload_settings=False)
                try:
                    if hasattr(self, '_sync_ayugram_notification'):
                        self._sync_ayugram_notification(show_if_idle=bool(val))
                    elif not bool(val):
                        self._cancel_background_notifications()
                except Exception as ayu_err:
                    self._plugin_log("WARN", f"AyuGram notification toggle error: {ayu_err}")
            items.append(Switch(
                key='background_work_ayugram_notifications',
                text=self._t('background_work_ayugram_notif_title'),
                subtext=self._t('background_work_ayugram_notif_sub'),
                default=self.get_setting('background_work_ayugram_notifications', False),
                on_change=_on_ayu_notif_toggle,
                link_alias='background_work_ayugram_notifications'
            ))
        elif self._is_exteragram_client():
            items.append(Divider())
            items.append(Header(text=self._t('background_work_section')))
            items.append(Switch(
                key='background_work_exteragram',
                text=self._t('background_work_toggle'),
                subtext=self._t('background_work_sub'),
                default=self.get_setting('background_work_exteragram', False),
                on_change=self._on_background_work_change,
                link_alias='background_work_exteragram'
            ))
        items += [
            Divider(),
            Header(text=self._t('other')),
            Switch(
                key='particles_in_settings',
                text=self._t('particles_in_settings'),
                icon='menu_feature_premium',
                default=self.get_setting('particles_in_settings', True),
                link_alias='particles_in_settings'
            ),
            Text(
                text=self._t('plugin_language'),
                icon='msg_language',
                create_sub_fragment=self.create_language_submenu,
                link_alias='plugin_language'
            ),
            Text(
                text=self._t('tour_replay_btn'),
                icon='msg_info',
                on_click=lambda ctx: self._show_replay_tour_picker(),
                link_alias='replay_tour'
            ),
        ]
        return items
