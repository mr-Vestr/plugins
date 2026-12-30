from ..core.deps import *

class _Bot_Ui_pick_broadcast_weekdays_sheet_62Mixin:
    def _pick_broadcast_weekdays_sheet(self, bot_id, bc_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        bc = next((x for x in (bot.get("broadcasts") or []) if str(x.get("id")) == str(bc_id)), None)
        if not bc:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        wd_keys = ["wd_mon", "wd_tue", "wd_wed", "wd_thu", "wd_fri", "wd_sat", "wd_sun"]
        selected = set(int(x) for x in (bc.get("weekdays") or []) if 0 <= int(x) <= 6)
        sheet, outer, _ = self._picker_sheet_container(act, frag, self._t('broadcast_weekdays'), None, None)
        items_list = LinearLayout(act)
        items_list.setOrientation(LinearLayout.VERTICAL)
        for d_idx, wk in enumerate(wd_keys):
            def on_toggled(val, d=d_idx):
                if val:
                    selected.add(d)
                else:
                    selected.discard(d)
            row, _ = self._picker_row(act, "", self._t(wk), d_idx in selected, on_toggled, bold_text=True)
            items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 6 if d_idx < 6 else 0))
        dark_container, dark_lp = self._picker_scrolled_list(act, items_list, 7, max_height_dp=340, wrap=True)
        outer.addView(dark_container, dark_lp)
        def on_save(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._update_broadcast_field(bot_id, bc_id, "weekdays", sorted(selected), reload_ui=True)
        outer.addView(self._picker_button(act, self._t('save'), on_save), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
