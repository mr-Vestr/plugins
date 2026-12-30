from ..core.deps import *

class _Bot_Settings_bots_1Mixin:
    def create_bots_submenu(self):
        bots = self._load_bots()
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not bots:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx,
                    self._t('no_bots'),
                    self._t('create_bot'),
                    self._show_create_bot_dialog,
                    self._t('create_custom_bot'),
                    lambda: self._show_import_code_editor_sheet(3),
                )))
            items.append(Divider())
            items.append(Text(
                text=self._t('bot_types_diff'),
                icon='msg_info',
                on_click=lambda c: self._show_bot_types_info_sheet()
            ))
            items.append(Text(
                text=self._t('import_bot'),
                icon='msg_download',
                on_click=lambda c: self._open_system_file_picker(lambda fp: self._handle_botbuilder_file(fp))
            ))
            items.append(Text(
                text=self._t('open_botfather'),
                icon='msg_bot',
                on_click=lambda c: self._open_botfather_webapp()
            ))
            return items
        items.append(Text(
            text=self._t('create_bot'),
            icon='msg_addbot',
            accent=True,
            on_click=self._show_create_bot_dialog
        ))
        items.append(Text(
            text=self._t('create_custom_bot'),
            icon='msg_customize',
            on_click=lambda c: self._show_import_code_editor_sheet(3)
        ))
        items.append(Text(
            text=self._t('bot_types_diff'),
            icon='msg_info',
            on_click=lambda c: self._show_bot_types_info_sheet()
        ))
        items.append(Divider())
        items.append(Text(
            text=self._t('open_botfather'),
            icon='msg_bot',
            on_click=lambda c: self._open_botfather_webapp()
        ))
        items.append(Text(
            text=self._t('import_bot'),
            icon='msg_download',
            on_click=lambda c: self._open_system_file_picker(lambda fp: self._handle_botbuilder_file(fp))
        ))
        if ctx:
            items.append(Divider())
            items.append(Custom(view=self._create_overall_bots_stats_view(ctx, bots)))
        items.append(Divider())
        for idx, bot in enumerate(bots):
            bid = bot.get("id")
            if ctx:
                card = self._create_bot_card_view(ctx, bot)
                if card:
                    items.append(Custom(view=card))
            items.append(Text(
                text=self._t('usage_stats'),
                icon='msg_stats',
                create_sub_fragment=lambda b_id=bid: self.create_bot_stats_submenu(b_id)
            ))
            items.append(Text(
                text=self._t('bot_settings'),
                icon='msg_settings',
                accent=True,
                create_sub_fragment=lambda b_id=bid: self.create_bot_settings_submenu(b_id)
            ))
            if idx < len(bots) - 1:
                items.append(Divider())
        return items
