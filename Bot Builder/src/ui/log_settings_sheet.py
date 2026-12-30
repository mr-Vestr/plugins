from ..core.deps import *

class _Bot_Ui_show_log_settings_sheet_44Mixin:
    def _show_log_settings_sheet(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        cur_levels = list(bot.get("log_levels") if isinstance(bot.get("log_levels"), list) else ["ERROR", "WARN", "INFO"])
        selected = set(str(x).upper() for x in cur_levels)
        lvls = [
            ("ERROR", self._t('log_lvl_error')),
            ("WARN", self._t('log_lvl_warn')),
            ("INFO", self._t('log_lvl_info')),
        ]
        lvl_icons = {"ERROR": "msg_block", "WARN": "msg_info", "INFO": "msg_list"}
        sheet, outer, _ = self._picker_sheet_container(act, frag, self._t('log_settings_title'), None, None)
        items_list = LinearLayout(act)
        items_list.setOrientation(LinearLayout.VERTICAL)
        for pos, (code, label) in enumerate(lvls):
            def on_toggled(val, c=code):
                if val:
                    selected.add(c)
                else:
                    selected.discard(c)
            row, _ = self._picker_row(act, "", label, code in selected, on_toggled, bold_text=True)
            try:
                rid = getattr(R_tg.drawable, lvl_icons.get(code, ""), 0)
                if rid:
                    iv = ImageView(act)
                    iv.setImageResource(rid)
                    iv.setColorFilter(Theme.getColor(Theme.key_dialogTextBlue), PorterDuff.Mode.SRC_IN)
                    row.addView(iv, 0, LayoutHelper.createLinear(22, 22, Gravity.CENTER_VERTICAL, 0, 0, 8, 0))
            except Exception:
                pass
            items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8 if pos < len(lvls) - 1 else 0))
        dark_container, dark_lp = self._picker_scrolled_list(act, items_list, len(lvls), max_height_dp=240, wrap=True)
        outer.addView(dark_container, dark_lp)

        def on_save(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._update_bot(bot_id, lambda b: b.update({"log_levels": list(selected)}))
        outer.addView(self._picker_button(act, self._t('save'), on_save), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
