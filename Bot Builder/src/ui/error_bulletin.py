from ..core.deps import *

class _Bot_Ui_show_error_bulletin_0Mixin:
    def _show_error_bulletin(self, title_msg, error_detail=None):
        err_text = f"{title_msg}\n{error_detail}" if error_detail else str(title_msg)
        def _copy():
            try:
                copy_to_clipboard(err_text)
                BulletinHelper.show_copied_to_clipboard(self._t('copied'))
            except Exception:
                pass
        def _show():
            try:
                icon_attr = getattr(R_tg.raw, 'error', 0)
                BulletinHelper.show_with_button(str(title_msg), icon_attr, self._t('copy'), _copy, None)
            except Exception:
                try:
                    BulletinHelper.show_error(str(title_msg))
                except Exception:
                    pass
        run_on_ui_thread(_show)
