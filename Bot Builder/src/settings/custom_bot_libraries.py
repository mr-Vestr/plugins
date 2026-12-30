from ..core.deps import *

class _Bot_Settings_custom_bot_libraries_15Mixin:
    def create_custom_bot_libraries_submenu(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
        os.makedirs(deps_dir, exist_ok=True)
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None

        def _on_add_lib(c=None):
            def _do_add(pkg_spec):
                self._install_packages_with_sheet(
                    [pkg_spec],
                    deps_dir,
                    bot_id=bot_id,
                    on_done=lambda v: (
                        BulletinHelper.show_success(self._t('lib_installed_ok')),
                        self._reload_ui()
                    )
                )
            self._show_lib_input_sheet(
                self._t('lib_add_title'),
                self._t('lib_add_hint'),
                "",
                "requests",
                self._t('lib_add_btn'),
                'lib_name_empty_err',
                _do_add,
            )

        libs = self._list_bot_libraries(bot_id)
        if not libs:
            if ctx:
                return [Custom(view=self._create_empty_state_view(ctx, self._t('lib_empty'), self._t('lib_add_title'), _on_add_lib))]
            return [
                Text(text=self._t('lib_add_btn'), icon='msg_add', accent=True, on_click=_on_add_lib),
            ]
        items = [
            Text(
                text=self._t('lib_add_title'),
                icon='msg_add',
                accent=True,
                on_click=_on_add_lib
            ),
            Text(
                text=self._t('lib_check_all_updates'),
                icon='msg_replace',
                on_click=lambda c, b_id=bot_id, dd=deps_dir: self._check_all_lib_updates(b_id, dd)
            ),
            Divider(),
        ]
        for l_idx, lib_info in enumerate(libs):
            if ctx:
                items.append(Custom(view=self._create_library_card_view(ctx, bot_id, lib_info)))
            items.append(Text(
                text=self._t('lib_check_update'),
                icon='msg_replace',
                accent=True,
                on_click=lambda c, b_id=bot_id, li=lib_info: self._check_lib_update(b_id, li)
            ))
            items.append(Text(
                text=self._t('lib_change_version'),
                icon='msg_edit',
                on_click=lambda c, b_id=bot_id, dd=deps_dir, li=lib_info: self._open_change_lib_version(b_id, dd, li)
            ))
            items.append(Text(
                text=self._t('delete'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b_id=bot_id, li=lib_info: self._confirm_delete_bot_library(b_id, li)
            ))
            if l_idx < len(libs) - 1:
                items.append(Divider())
        return items
