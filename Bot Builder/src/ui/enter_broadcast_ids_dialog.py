from ..core.deps import *

class _Bot_Ui_enter_broadcast_ids_dialog_64Mixin:
    def _enter_broadcast_ids_dialog(self, bot_id, bc_id):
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
        dp = AndroidUtilities.dp
        cur_ids = [str(x) for x in (bc.get("target_ids") or []) if str(x).strip()]
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, self._t('broadcast_add_by_id'), self._t('broadcast_enter_ids_hint'), ("UtyaDuck/26", 26)
        )
        input_box = LinearLayout(act)
        input_box.setOrientation(LinearLayout.VERTICAL)
        input_box.setPadding(dp(16), dp(12), dp(16), dp(12))
        try:
            ibg = GradientDrawable()
            ibg.setShape(GradientDrawable.RECTANGLE)
            ibg.setCornerRadius(dp(20))
            ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            ibg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
            input_box.setBackground(ibg)
        except Exception:
            pass
        ed = EditTextBoldCursor(act)
        ed.setHint("123456789")
        ed.setSingleLine(True)
        ed.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            ed.setBackgroundDrawable(None)
            ed.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            ed.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        input_box.addView(ed, LayoutHelper.createLinear(-1, -2))
        outer.addView(input_box, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))

        def on_save(v=None):
            raw_ed = ed.getText()
            raw = raw_ed.toString() if raw_ed is not None and hasattr(raw_ed, "toString") else str(raw_ed or "")
            try:
                AndroidUtilities.hideKeyboard(ed)
            except Exception:
                pass
            new_list = list(cur_ids)
            seen = set(new_list)
            for tok in re.split(r"[\s,;]+", raw):
                tok = tok.strip()
                if tok and tok not in seen:
                    seen.add(tok)
                    new_list.append(tok)
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._update_broadcast_field(bot_id, bc_id, "target_ids", new_list, reload_ui=True)
            run_on_ui_thread(lambda n=len(new_list): BulletinHelper.show_success(self._t('broadcast_ids_saved', n=n)))
        outer.addView(self._picker_button(act, self._t('save'), on_save), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
