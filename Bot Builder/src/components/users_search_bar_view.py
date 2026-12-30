from ..core.deps import *

class _Bot_Ui_create_users_search_bar_view_60Mixin:
    def _create_users_search_bar_view(self, context, bot_id):
        dp = AndroidUtilities.dp
        outer = FrameLayout(context)
        outer.setPadding(dp(16), dp(8), dp(16), dp(6))
        try:
            accent_color = Theme.getColor(Theme.key_featuredStickers_addButton)
        except Exception:
            accent_color = 0xFF8B5CF6
        try:
            bg_color = Theme.getColor(Theme.key_windowBackgroundWhite)
        except Exception:
            bg_color = 0xFF1A1A1F
        try:
            text_color = Theme.getColor(Theme.key_windowBackgroundWhiteBlackText)
            hint_color = Theme.getColor(Theme.key_windowBackgroundWhiteHintText)
            gray_color = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText)
        except Exception:
            text_color = Color.WHITE
            hint_color = 0xFF8E8E93
            gray_color = 0xFF8E8E93
        try:
            btn_icon_color = Theme.getColor(Theme.key_featuredStickers_buttonText)
        except Exception:
            btn_icon_color = Color.WHITE
        pill = LinearLayout(context)
        pill.setOrientation(LinearLayout.HORIZONTAL)
        pill.setGravity(Gravity.CENTER_VERTICAL)
        pill.setMinimumHeight(dp(48))
        pill.setPadding(dp(18), dp(4), dp(5), dp(4))
        try:
            pill_bg = GradientDrawable()
            pill_bg.setShape(GradientDrawable.RECTANGLE)
            pill_bg.setCornerRadius(dp(26))
            pill_bg.setColor(bg_color)
            pill_bg.setStroke(dp(1.5), accent_color)
            pill.setBackground(pill_bg)
        except Exception:
            pass
        cur_q = str(getattr(self, '_users_search_query', '') or '')
        edit = EditTextBoldCursor(context)
        edit.setText(cur_q)
        edit.setHint(self._t('search_users_sub'))
        edit.setSingleLine(True)
        edit.setHorizontallyScrolling(True)
        edit.setHorizontalFadingEdgeEnabled(True)
        edit.setFadingEdgeLength(dp(26))
        edit.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
        edit.setBackground(None)
        edit.setPadding(0, dp(4), dp(6), dp(4))
        try:
            edit.setTextColor(text_color)
            edit.setHintTextColor(hint_color)
            edit.setCursorColor(accent_color)
        except Exception:
            pass
        try:
            EditorInfoCls = find_class("android.view.inputmethod.EditorInfo")
            if EditorInfoCls is not None:
                edit.setImeOptions(jint(EditorInfoCls.IME_ACTION_SEARCH))
        except Exception:
            pass
        clear_btn = ImageView(context)
        try:
            clear_btn.setImageResource(getattr(R_tg.drawable, 'msg_close', 0))
            clear_btn.setColorFilter(gray_color, PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        clear_btn.setPadding(dp(6), dp(6), dp(6), dp(6))
        clear_btn.setVisibility(View.VISIBLE if cur_q else View.GONE)
        search_btn = FrameLayout(context)
        try:
            sbtn_bg = GradientDrawable()
            sbtn_bg.setShape(GradientDrawable.RECTANGLE)
            sbtn_bg.setCornerRadius(dp(19))
            sbtn_bg.setColor(accent_color)
            search_btn.setBackground(sbtn_bg)
        except Exception:
            pass
        search_iv = ImageView(context)
        try:
            search_iv.setImageResource(getattr(R_tg.drawable, 'msg_search', 0))
            search_iv.setColorFilter(btn_icon_color, PorterDuff.Mode.SRC_IN)
        except Exception:
            pass
        search_btn.addView(search_iv, LayoutHelper.createFrame(20, 20, Gravity.CENTER))

        def _do_search(v=None):
            try:
                edit.clearFocus()
                edit.setFocusable(False)
                edit.setFocusableInTouchMode(False)
                AndroidUtilities.hideKeyboard(edit)
            except Exception:
                pass
            val = str(edit.getText() or "")
            self._set_users_search(val)

        def _do_clear(v=None):
            try:
                edit.setText("")
            except Exception:
                pass
            if str(getattr(self, '_users_search_query', '') or ''):
                self._set_users_search("")

        clear_btn.setOnClickListener(OnClickListener(_do_clear))
        search_btn.setOnClickListener(OnClickListener(_do_search))
        
        try:
            edit.setFocusable(False)
            edit.setFocusableInTouchMode(False)
            edit.setClickable(True)
            def _enable_edit_focus(v=None):
                try:
                    edit.setFocusable(True)
                    edit.setFocusableInTouchMode(True)
                    edit.requestFocus()
                    AndroidUtilities.showKeyboard(edit)
                except Exception:
                    pass
            edit.setOnClickListener(OnClickListener(_enable_edit_focus))
            OnTouchCls = find_class("android.view.View$OnTouchListener")
            MotionEventCls = find_class("android.view.MotionEvent")
            if OnTouchCls is not None and MotionEventCls is not None:
                class _SearchEnableTouch(dynamic_proxy(OnTouchCls)):
                    def onTouch(self_t, v, ev):
                        try:
                            if ev is not None and ev.getAction() == MotionEventCls.ACTION_DOWN:
                                if not edit.isFocusableInTouchMode():
                                    edit.setFocusable(True)
                                    edit.setFocusableInTouchMode(True)
                        except Exception:
                            pass
                        return False
                edit.setOnTouchListener(_SearchEnableTouch())
        except Exception:
            pass
        try:
            OnFocusCls = find_class("android.view.View$OnFocusChangeListener")
            if OnFocusCls is not None:
                class _SearchKbFocus(dynamic_proxy(OnFocusCls)):
                    def onFocusChange(self_f, v, has_focus):
                        if has_focus:
                            try:
                                fr = get_last_fragment()
                                ac = fr.getParentActivity() if fr else None
                                if ac and ac.getWindow():
                                    WM_LP = find_class("android.view.WindowManager$LayoutParams")
                                    if WM_LP is not None:
                                        ac.getWindow().setSoftInputMode(jint(WM_LP.SOFT_INPUT_ADJUST_RESIZE))
                            except Exception:
                                pass
                            try:
                                RectCls = find_class("android.graphics.Rect")
                                class _ScrollIntoViewRun(dynamic_proxy(Runnable)):
                                    def run(self_s):
                                        try:
                                            if RectCls is not None:
                                                r = RectCls(0, 0, outer.getWidth(), outer.getHeight() + dp(80))
                                                outer.requestRectangleOnScreen(r, False)
                                        except Exception:
                                            pass
                                outer.postDelayed(_ScrollIntoViewRun(), 220)
                            except Exception:
                                pass
                edit.setOnFocusChangeListener(_SearchKbFocus())
        except Exception:
            pass
        try:
            OnEditorActionCls = find_class("android.widget.TextView$OnEditorActionListener")
            if OnEditorActionCls is not None:
                class _SearchActionListener(dynamic_proxy(OnEditorActionCls)):
                    def onEditorAction(self_l, tv, action_id, event):
                        _do_search()
                        return True
                edit.setOnEditorActionListener(_SearchActionListener())
        except Exception:
            pass
        try:
            TW = find_class("android.text.TextWatcher")
            if TW is not None:
                class _SearchTW(dynamic_proxy(TW)):
                    def beforeTextChanged(self_tw, s, start, count, after):
                        pass
                    def onTextChanged(self_tw, s, start, before, count):
                        pass
                    def afterTextChanged(self_tw, s):
                        txt = s.toString() if s is not None and hasattr(s, "toString") else str(s or "")
                        clear_btn.setVisibility(View.VISIBLE if txt else View.GONE)
                edit.addTextChangedListener(_SearchTW())
        except Exception:
            pass
        pill.addView(edit, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL))
        pill.addView(clear_btn, LayoutHelper.createLinear(32, 32, Gravity.CENTER_VERTICAL, 2, 0, 4, 0))
        pill.addView(search_btn, LayoutHelper.createLinear(52, 38, Gravity.CENTER_VERTICAL, 2, 0, 0, 0))
        outer.addView(pill, LayoutHelper.createFrame(-1, -2))
        return outer
