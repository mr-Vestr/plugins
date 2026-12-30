from ..core.deps import *

class _Bot_Ui_show_change_bot_token_dialog_7Mixin:
    def _show_change_bot_token_dialog(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        if bot.get("bot_type") == "custom_python" and not str(bot.get("token") or "").strip():
            try:
                BulletinHelper.show_info(self._t('change_token_custom_in_code'))
            except Exception:
                pass
            return
        dp = AndroidUtilities.dp
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, self._t('change_token_title'), self._t('change_token_sub'), ("UtyaDuck/26", 26)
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
        edit = EditTextBoldCursor(act)
        edit.setText(str(bot.get("token") or ""))
        edit.setHint(self._t('token_hint'))
        edit.setSingleLine(True)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            edit.setBackgroundDrawable(None)
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        input_box.addView(edit, LayoutHelper.createLinear(-1, -2))
        outer.addView(input_box, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
        base_loading_txt = str(self._t('loading_bot_data') or "Loading...").rstrip(".")
        loading_box, loading_tv = self._create_lush_loading_card(act, base_loading_txt)
        loading_box.setVisibility(View.GONE)
        outer.addView(loading_box, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 16))
        btn_holder = FrameLayout(act)
        def on_save(v=None):
            raw_ed = edit.getText()
            raw_str = raw_ed.toString() if raw_ed is not None and hasattr(raw_ed, "toString") else str(raw_ed or "")
            token = self._sanitize_token(raw_str)
            try:
                AndroidUtilities.hideKeyboard(edit)
            except Exception:
                pass
            if not token:
                self._show_error_bulletin(self._t('bot_add_error'), "Empty token")
                return
            sticker_ch = None
            try:
                for ci in range(outer.getChildCount()):
                    ch = outer.getChildAt(ci)
                    if str(ch.getTag()) == STICKER_TAG:
                        sticker_ch = ch
                        self.load_sticker_with_fallback(ch, "UtyaDuck/16", 16, "90_90", animate=False)
                        break
            except Exception:
                pass
            try:
                input_box.animate().alpha(0.0).scaleX(0.95).scaleY(0.95).setDuration(160).withEndAction(
                    lambda: input_box.setVisibility(View.GONE)
                ).start()
                btn_holder.animate().alpha(0.0).translationY(dp(12)).setDuration(160).withEndAction(
                    lambda: btn_holder.setVisibility(View.GONE)
                ).start()
            except Exception:
                input_box.setVisibility(View.GONE)
                btn_holder.setVisibility(View.GONE)
            loading_box.setVisibility(View.VISIBLE)
            loading_box.setAlpha(0.0)
            loading_box.setScaleX(0.92)
            loading_box.setScaleY(0.92)
            loading_box.setTranslationY(dp(16))
            try:
                loading_box.animate().alpha(1.0).scaleX(1.0).scaleY(1.0).translationY(0.0).setDuration(320).start()
            except Exception:
                loading_box.setAlpha(1.0)
            anim_step = [0]
            def _pulse():
                try:
                    if loading_box.getVisibility() != View.VISIBLE or not sheet.isShowing():
                        return
                except Exception:
                    return
                anim_step[0] += 1
                dots = "." * ((anim_step[0] % 3) + 1)
                try:
                    loading_tv.setText(base_loading_txt + dots)
                except Exception:
                    pass
                if sticker_ch is not None:
                    try:
                        sc = 1.06 if (anim_step[0] % 2 == 1) else 1.0
                        sticker_ch.animate().scaleX(sc).scaleY(sc).setDuration(380).start()
                    except Exception:
                        pass
                AndroidUtilities.runOnUIThread(Runnable(_pulse), 400)
            try:
                AndroidUtilities.runOnUIThread(Runnable(_pulse), 400)
            except Exception:
                pass
            threading.Thread(target=self._change_bot_token_worker, args=(bot_id, token, sheet), daemon=True).start()
        btn_holder.addView(self._picker_button(act, self._t('save'), on_save), LayoutHelper.createFrame(-1, -2))
        outer.addView(btn_holder, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
