from ..core.deps import *

class _Bot_Ui_attached_function_actions_dialog_35Mixin:
    def _attached_function_actions_dialog(self, bot_id, h_type, h_id, f_idx, fn_title):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        opts = [self._t('move_up'), self._t('move_down'), self._t('detach_processor')]
        builder = AlertDialogBuilder(act)
        builder.set_title(fn_title)
        def on_pick(d, which):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                for h in (b.get("handlers") or {}).get(h_type, []):
                    if str(h.get("id")) == str(h_id):
                        fl = h.setdefault("functions", [])
                        if not (0 <= f_idx < len(fl)):
                            break
                        if which == 0 and f_idx > 0:
                            fl[f_idx], fl[f_idx - 1] = fl[f_idx - 1], fl[f_idx]
                        elif which == 1 and f_idx < len(fl) - 1:
                            fl[f_idx], fl[f_idx + 1] = fl[f_idx + 1], fl[f_idx]
                        elif which == 2:
                            fl.pop(f_idx)
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_items(opts, on_pick)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        builder.show()
