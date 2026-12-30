from ..core.deps import *

class _Bot_Ui_show_templates_action_sheet_18Mixin:
    def _show_templates_action_sheet(self, title, options, on_select_cb, subtitle="", sticker=None, action_pill=None):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act or (not options and not action_pill):
            return
        sheet, outer, _ = self._picker_sheet_container(act, frag, title, subtitle or None, sticker)
        items_list = LinearLayout(act)
        items_list.setOrientation(LinearLayout.VERTICAL)
        for pos, opt in enumerate(options):
            lbl = str(opt[0])
            sub = str(opt[1]) if len(opt) > 1 and opt[1] else ""
            badge = str(opt[2]) if len(opt) > 2 and opt[2] else ""
            icon_name = str(opt[3]) if len(opt) > 3 and opt[3] else ""
            def on_tap(p=pos):
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                on_select_cb(p)
            row, _ = self._picker_row(
                act, badge, lbl, False, None, on_click=on_tap,
                subtitle=sub, center_text=(not bool(sub)), bold_text=True
            )
            if icon_name:
                try:
                    rid = getattr(R_tg.drawable, icon_name, 0)
                    if rid:
                        iv = ImageView(act)
                        iv.setImageResource(rid)
                        iv.setColorFilter(Theme.getColor(Theme.key_dialogTextBlue), PorterDuff.Mode.SRC_IN)
                        if not sub and not badge:
                            row.setGravity(Gravity.CENTER)
                            if row.getChildCount() > 0:
                                tc = row.getChildAt(0)
                                tc.setLayoutParams(LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
                            row.addView(iv, 0, LayoutHelper.createLinear(22, 22, Gravity.CENTER_VERTICAL, 0, 0, 8, 0))
                        else:
                            row.addView(iv, 0, LayoutHelper.createLinear(24, 24, Gravity.CENTER_VERTICAL, 4, 0, 12, 0))
                except Exception:
                    pass
            items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8 if pos < len(options) - 1 else 0))
        if options:
            need_scroll = len(options) > 5
            dark_container, dark_lp = self._picker_scrolled_list(
                act, items_list, len(options),
                max_height_dp=(290 if need_scroll else None),
                wrap=(not need_scroll)
            )
            outer.addView(dark_container, dark_lp)
        if action_pill:
            p_icon, p_label, p_cb = action_pill
            def _on_pill_tap(v=None):
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                if p_cb:
                    p_cb()
            pill_view = self._picker_icon_pill(act, p_icon, p_label, _on_pill_tap)
            pill_wrap, center_pill_fn = self._picker_options_row(act, [pill_view])
            outer.addView(pill_wrap, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, AndroidUtilities.dp(10), PICKER_BUTTON_PAD_H, AndroidUtilities.dp(2)))
            try:
                pill_wrap.post(center_pill_fn)
            except Exception:
                pass
        outer.addView(self._picker_button(act, self._t('close'), lambda v=None: sheet.dismiss()), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
