from ..core.deps import *

class _Bot_Settings_settings_0Mixin:
    def create_settings(self):
        settings = []
        settings.append(Header(text=self._t('main_section')))
        settings.append(Text(
            text=self._t('bot_constructor'),
            icon='msg_bots',
            create_sub_fragment=self.create_bots_submenu,
            link_alias='bot_constructor'
        ))
        settings.append(Text(
            text=self._t('plugin_settings'),
            icon='msg_settings',
            create_sub_fragment=self.create_plugin_settings_submenu,
            link_alias='plugin_settings'
        ))
        settings.append(Divider())
        settings.append(Header(text=self._t('contacts')))
        settings.append(Text(
            text=self._t('channel'),
            icon='msg_channel',
            on_click=self._open_channel_link,
            on_long_click=self._copy_channel_link
        ))
        settings.append(Text(
            text=self._t('personal'),
            icon='msg_contacts',
            on_click=lambda ctx: self._open_personal_link(ctx),
            on_long_click=self._copy_personal_link
        ))
        settings.append(Text(
            text=self._t('support_me'),
            icon='menu_feature_reactions',
            accent=True,
            on_click=self._show_support_me_menu,
            link_alias='support_me'
        ))
        settings.append(Divider())
        settings.append(Header(text=self._t('other')))
        settings.append(Text(
            text=self._t('how_it_works'),
            icon='msg_info',
            on_click=self._show_how_it_works,
            link_alias='how_it_works'
        ))
        _ver_title = self._t('plugin_version').split('—')[0].strip()
        settings.append(Text(
            text=_ver_title,
            icon='msg_settings',
            on_click=lambda ctx: self._show_version_dialog(ctx),
            link_alias='plugin_version'
        ))
        settings.append(Divider())
        return settings
