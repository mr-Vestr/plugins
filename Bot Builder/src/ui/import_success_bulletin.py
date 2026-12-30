from ..core.deps import *

class _Bot_Ui_show_import_success_bulletin_46Mixin:
    def _show_import_success_bulletin(self, bot_id, bname):
        def _show():
            try:
                msg = self._t('import_success', name=bname)
                in_plugin_settings = False
                try:
                    frag = get_last_fragment()
                    if frag is not None:
                        p_obj = self._get_private_field(frag, "plugin")
                        if p_obj is not None and str(p_obj.getId()) == str(self.id):
                            in_plugin_settings = True
                except Exception:
                    pass
                if in_plugin_settings:
                    BulletinHelper.show_success(msg)
                else:
                    icon_attr = getattr(R_tg.raw, 'ic_download', 0) or getattr(R_tg.raw, 'info', 0)
                    BulletinHelper.show_with_button(
                        msg, icon_attr, self._t('settings_btn'),
                        lambda: self._open_bot_settings_fragment(bot_id), None
                    )
            except Exception:
                try:
                    BulletinHelper.show_success(self._t('import_success', name=bname))
                except Exception:
                    pass
        run_on_ui_thread(_show)
