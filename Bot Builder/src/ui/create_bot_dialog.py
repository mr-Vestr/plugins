from ..core.deps import *

class _Bot_Ui_show_create_bot_dialog_1Mixin:
    def _show_create_bot_dialog(self, _=None):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        sheet, outer, _ = self._picker_sheet_container(
            act, frag, self._t('create_bot_title'), self._t('enter_token'), ("UtyaDuck/26", 26)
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

        loading_box = LinearLayout(act)
        loading_box.setOrientation(LinearLayout.VERTICAL)
        loading_box.setGravity(Gravity.CENTER)
        loading_box.setPadding(dp(18), dp(16), dp(18), dp(16))
        loading_box.setVisibility(View.GONE)
        try:
            lbg = GradientDrawable()
            lbg.setShape(GradientDrawable.RECTANGLE)
            lbg.setCornerRadius(dp(20))
            lbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            lbg.setStroke(dp(1.5), Theme.getColor(Theme.key_featuredStickers_addButton))
            loading_box.setBackground(lbg)
        except Exception:
            pass
        loading_row = LinearLayout(act)
        loading_row.setOrientation(LinearLayout.HORIZONTAL)
        loading_row.setGravity(Gravity.CENTER)
        base_loading_txt = str(self._t('loading_bot_data') or "Loading...").rstrip(".")
        loading_tv = TextView(act)
        loading_tv.setText(base_loading_txt + "...")
        loading_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        try:
            loading_tv.setTypeface(AndroidUtilities.bold())
            loading_tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        except Exception:
            pass
        loading_row.addView(loading_tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
        loading_box.addView(loading_row, LayoutHelper.createLinear(-1, -2))
        pb_bar = ProgressBar(act, None, 16842872)
        try:
            pb_bar.setIndeterminate(True)
            if pb_bar.getIndeterminateDrawable() is not None:
                pb_bar.getIndeterminateDrawable().setColorFilter(Theme.getColor(Theme.key_featuredStickers_addButton), PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        loading_box.addView(pb_bar, LayoutHelper.createLinear(-1, 6, 0, 12, 0, 0))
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
                self._plugin_log("ERROR", "Add bot failed: empty token")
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
            def _pulse_step():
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
                AndroidUtilities.runOnUIThread(Runnable(_pulse_step), 400)
            try:
                AndroidUtilities.runOnUIThread(Runnable(_pulse_step), 400)
            except Exception:
                pass
            threading.Thread(target=self._add_bot_worker, args=(token, sheet), daemon=True).start()
        save_btn = self._picker_button(act, self._t('save'), on_save)
        btn_holder.addView(save_btn, LayoutHelper.createFrame(-1, -2))
        outer.addView(btn_holder, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
