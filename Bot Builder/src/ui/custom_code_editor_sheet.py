from ..core.deps import *

class _Bot_Ui_show_custom_code_editor_sheet_31Mixin:
    def _show_custom_code_editor_sheet(self, title, cur_val, on_save, hint=""):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        prov = frag.getResourceProvider() if (frag and hasattr(frag, "getResourceProvider")) else None
        sheet = BottomSheet(act, True, prov) if prov else BottomSheet(act, True)
        try:
            sheet.setApplyBottomPadding(False)
            sheet.setApplyTopPadding(False)
        except Exception:
            pass
        root = LinearLayout(act)
        root.setOrientation(LinearLayout.VERTICAL)
        root.setPadding(dp(18), dp(14), dp(18), dp(18))
        try:
            bg_d = GradientDrawable()
            bg_d.setShape(GradientDrawable.RECTANGLE)
            r24 = float(dp(24))
            bg_d.setCornerRadii(jarray('f')([r24, r24, r24, r24, 0.0, 0.0, 0.0, 0.0]))
            bg_d.setColor(Theme.getColor(Theme.key_dialogBackground))
            root.setBackground(bg_d)
        except Exception:
            pass
        handle = View(act)
        try:
            hd = GradientDrawable()
            hd.setShape(GradientDrawable.RECTANGLE)
            hd.setCornerRadius(dp(2))
            hd.setColor(Theme.getColor(Theme.key_sheet_scrollUp))
            handle.setBackground(hd)
        except Exception:
            pass
        h_lp = LayoutHelper.createLinear(36, 4, Gravity.CENTER_HORIZONTAL)
        h_lp.bottomMargin = dp(12)
        root.addView(handle, h_lp)
        tv_title = TextView(act)
        tv_title.setText(str(title))
        tv_title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18)
        tv_title.setTypeface(AndroidUtilities.bold())
        try:
            tv_title.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        except Exception:
            pass
        root.addView(tv_title, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 6))
        if hint:
            tv_hint = TextView(act)
            tv_hint.setText(str(hint))
            tv_hint.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
            try:
                tv_hint.setTextColor(Theme.getColor(Theme.key_dialogTextGray2))
            except Exception:
                pass
            root.addView(tv_hint, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 10))
        code_box = ScrollView(act)
        try:
            cb_bg = GradientDrawable()
            cb_bg.setShape(GradientDrawable.RECTANGLE)
            cb_bg.setCornerRadius(dp(14))
            cb_bg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            cb_bg.setStroke(dp(2), Theme.getColor(Theme.key_featuredStickers_addButton))
            code_box.setBackground(cb_bg)
        except Exception:
            pass
        code_box.setPadding(dp(12), dp(10), dp(12), dp(10))
        edit = EditTextBoldCursor(act)
        edit.setText(str(cur_val or ""))
        edit.setSingleLine(False)
        edit.setMinLines(7)
        edit.setGravity(Gravity.TOP | Gravity.LEFT)
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13)
        edit.setTypeface(Typeface.MONOSPACE)
        edit.setBackground(None)
        try:
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_dialogTextGray2))
            edit.setCursorColor(Theme.getColor(Theme.key_featuredStickers_addButton))
        except Exception:
            pass
        edit.setHint("print(text)\n# send(uid, 'ok')")
        code_box.addView(edit, LayoutHelper.createFrame(-1, -2))
        self._attach_keep_scroll_listener(code_box, True, always_disallow=True)
        root.addView(code_box, LayoutHelper.createLinear(-1, 220, 0, 0, 0, 10))

        def _do_paste(v=None):
            try:
                CM = find_class("android.content.ClipboardManager")
                cm = act.getSystemService("clipboard")
                if cm is not None and cm.hasPrimaryClip():
                    clip = cm.getPrimaryClip()
                    if clip is not None and clip.getItemCount() > 0:
                        t_clip = clip.getItemAt(0).coerceToText(act)
                        if t_clip is not None:
                            edit.setText(str(t_clip))
            except Exception:
                pass

        def _do_copy(v=None):
            try:
                copy_to_clipboard(str(edit.getText() or ""))
                BulletinHelper.show_copied_to_clipboard(self._t('copied'))
            except Exception:
                pass

        def _do_clear(v=None):
            edit.setText("")

        pills_row = LinearLayout(act)
        pills_row.setOrientation(LinearLayout.HORIZONTAL)
        pills_row.setGravity(Gravity.CENTER)
        pills_row.addView(self._picker_icon_pill(act, 'msg_copy', self._t('copy'), _do_copy), LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
        pills_row.addView(self._picker_icon_pill(act, 'msg_log', self._t('paste'), _do_paste), LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
        pills_row.addView(self._picker_icon_pill(act, 'msg_delete', self._t('clear'), _do_clear), LayoutHelper.createLinear(-2, -2, Gravity.CENTER))
        p_hsv = HorizontalScrollView(act)
        p_hsv.setHorizontalScrollBarEnabled(False)
        p_hsv.setFillViewport(True)
        try:
            p_hsv.setHorizontalFadingEdgeEnabled(True)
            p_hsv.setFadingEdgeLength(dp(16))
        except Exception:
            pass
        p_hsv.addView(pills_row, FrameLayout.LayoutParams(-2, -2))
        root.addView(p_hsv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 14))
        btn_row = LinearLayout(act)
        btn_row.setOrientation(LinearLayout.HORIZONTAL)
        btn_cancel = TextView(act)
        btn_cancel.setText(self._t('cancel'))
        btn_cancel.setGravity(Gravity.CENTER)
        btn_cancel.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        btn_cancel.setTypeface(AndroidUtilities.bold())
        try:
            c_bg = GradientDrawable()
            c_bg.setShape(GradientDrawable.RECTANGLE)
            c_bg.setCornerRadius(dp(22))
            c_bg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            btn_cancel.setBackground(c_bg)
            btn_cancel.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
        except Exception:
            pass
        def _on_cancel_click(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
        btn_cancel.setOnClickListener(OnClickListener(_on_cancel_click))
        btn_row.addView(btn_cancel, LayoutHelper.createLinear(0, 44, 1.0, 0, 0, 8, 0))
        btn_save = TextView(act)
        btn_save.setText(self._t('save'))
        btn_save.setGravity(Gravity.CENTER)
        btn_save.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        btn_save.setTypeface(AndroidUtilities.bold())
        try:
            s_bg = GradientDrawable()
            s_bg.setShape(GradientDrawable.RECTANGLE)
            s_bg.setCornerRadius(dp(22))
            s_bg.setColor(Theme.getColor(Theme.key_featuredStickers_addButton))
            btn_save.setBackground(s_bg)
            btn_save.setTextColor(Theme.getColor(Theme.key_featuredStickers_buttonText))
        except Exception:
            pass
        def _on_save_click(v=None):
            val = str(edit.getText() or "")
            try:
                sheet.dismiss()
            except Exception:
                pass
            on_save(val)
        btn_save.setOnClickListener(OnClickListener(_on_save_click))
        btn_row.addView(btn_save, LayoutHelper.createLinear(0, 44, 1.3, 8, 0, 0, 0))
        root.addView(btn_row, LayoutHelper.createLinear(-1, -2))
        sheet.setCustomView(root)
        sheet.show()
