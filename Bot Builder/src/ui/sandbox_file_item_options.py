from ..core.deps import *

class _Bot_Ui_show_sandbox_file_item_options_54Mixin:
    def _show_sandbox_file_item_options(self, fname, fpath, anchor_view=None, sandbox_dir=None):
        try:
            frag = get_last_fragment()
            if not frag:
                return
            ItemOptionsCls = find_class("org.telegram.ui.Components.ItemOptions")
            if ItemOptionsCls is None or anchor_view is None:
                self._rename_sandbox_file_sheet(fname, fpath)
                return
            options = ItemOptionsCls.makeOptions(frag, anchor_view)
            class _RunOpt(dynamic_proxy(Runnable)):
                def __init__(self_r, fn):
                    super().__init__()
                    self_r._fn = fn
                def run(self_r):
                    try:
                        self_r._fn()
                    except Exception:
                        pass
            open_ic = int(getattr(R_tg.drawable, 'msg_openin', 0))
            edit_ic = int(getattr(R_tg.drawable, 'msg_edit', 0))
            del_ic = int(getattr(R_tg.drawable, 'msg_delete', 0))
            def _open_ext_file():
                try:
                    import mimetypes
                    act_f = frag.getParentActivity()
                    if not act_f:
                        return
                    prov = frag.getResourceProvider() if hasattr(frag, "getResourceProvider") else None
                    cache_copy = os.path.join(get_cache_dir(), fname)
                    shutil.copy2(fpath, cache_copy)
                    mime = mimetypes.guess_type(fname)[0] or "application/octet-stream"
                    AndroidUtilities.openForView(File(cache_copy), fname, mime, act_f, prov, False)
                except Exception as oe:
                    self._show_error_bulletin(self._t('log_open_error'), str(oe))
            options.add(jint(open_ic), self._t('open_in'), _RunOpt(_open_ext_file))
            _MEDIA_NO_TEXT_EXTS = (
                ".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic", ".heif",
                ".tiff", ".tif", ".ico", ".mp4", ".mov", ".mkv", ".avi", ".webm",
                ".3gp", ".flv", ".wmv", ".m4v", ".mpeg", ".mpg", ".ts"
            )
            if not str(fname or "").lower().endswith(_MEDIA_NO_TEXT_EXTS):
                txt_ic = int(getattr(R_tg.drawable, 'msg_log', 0))
                options.add(jint(txt_ic), self._t('read_as_text'), _RunOpt(lambda: self._show_text_file_editor_sheet(os.path.dirname(fpath), existing_path=fpath, existing_name=fname)))
            options.add(jint(edit_ic), self._t('rename_file'), _RunOpt(lambda: self._rename_sandbox_file_sheet(fname, fpath)))
            options.add(jint(del_ic), self._t('delete_file'), Theme.key_text_RedRegular, Theme.key_text_RedRegular, _RunOpt(lambda: self._confirm_delete_sandbox_file(fname, fpath)))
            options.show()
        except Exception as e:
            self._plugin_log("WARN", f"ItemOptions file error: {e}")
