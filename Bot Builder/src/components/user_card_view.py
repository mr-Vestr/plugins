from ..core.deps import *

class _Bot_Ui_create_user_card_view_70Mixin:
    def _create_user_card_view(self, context, u, bot_id=None, uid_k=None, is_custom_py=False):
        dp = AndroidUtilities.dp
        card = LinearLayout(context)
        card.setOrientation(LinearLayout.VERTICAL)
        card.setPadding(dp(18), dp(16), dp(18), dp(16))
        try:
            bg = GradientDrawable()
            bg.setShape(GradientDrawable.RECTANGLE)
            bg.setCornerRadius(dp(18))
            bg.setColor(Theme.getColor(Theme.key_windowBackgroundWhite))
            card.setBackground(bg)
        except Exception:
            pass
        row = LinearLayout(context)
        row.setOrientation(LinearLayout.HORIZONTAL)
        row.setGravity(Gravity.CENTER_VERTICAL)
        circle = FrameLayout(context)
        cbg = GradientDrawable()
        cbg.setShape(GradientDrawable.OVAL)
        try:
            cbg.setColor(Theme.getColor(Theme.key_featuredStickers_addButton))
        except Exception:
            cbg.setColor(0xFF33A8E6)
        circle.setBackground(cbg)
        u_av = str(u.get("avatar_path") or "")
        u_loaded = False
        if u_av and os.path.exists(u_av):
            try:
                bmp = BitmapFactory.decodeFile(u_av)
                if bmp is not None:
                    iv = ImageView(context)
                    iv.setImageBitmap(bmp)
                    iv.setScaleType(ImageView.ScaleType.CENTER_CROP)
                    try:
                        ov = GradientDrawable()
                        ov.setShape(GradientDrawable.OVAL)
                        ov.setColor(Color.TRANSPARENT)
                        iv.setBackground(ov)
                        iv.setClipToOutline(True)
                    except Exception:
                        pass
                    circle.addView(iv, LayoutHelper.createFrame(60, 60, Gravity.CENTER))
                    u_loaded = True
            except Exception:
                pass
        if not u_loaded:
            iv = ImageView(context)
            try:
                iv.setImageResource(getattr(R_tg.drawable, 'msg_contacts', 0))
                iv.setColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN)
            except Exception:
                pass
            iv.setPadding(dp(16), dp(16), dp(16), dp(16))
            circle.addView(iv, LayoutHelper.createFrame(60, 60, Gravity.CENTER))
        _prof_uid = None
        try:
            _raw_id = u.get("id")
            if _raw_id is not None and str(_raw_id).strip().lstrip("-").isdigit():
                _prof_uid = int(str(_raw_id).strip())
        except Exception:
            _prof_uid = None
        _prof_uname = str(u.get("username") or "").lstrip("@").strip()
        if _prof_uname or (_prof_uid is not None and _prof_uid > 0):
            try:
                _av_rbg = GradientDrawable()
                _av_rbg.setShape(GradientDrawable.OVAL)
                _av_rbg.setColor(Color.WHITE)
                _av_ripple = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#40FFFFFF")), None, _av_rbg)
                circle.setForeground(_av_ripple)
            except Exception:
                pass
            circle.setClickable(True)
            circle.setFocusable(True)
            def _open_user_profile(v=None, _uid=_prof_uid, _un=_prof_uname):
                try:
                    frag = get_last_fragment()
                    if frag is None:
                        return
                    cur_acc = int(UserConfig.selectedAccount)
                    mc = MessagesController.getInstance(jint(cur_acc))
                    if _uid is not None and _uid > 0 and mc is not None and mc.getUser(jlong(_uid)) is not None:
                        ProfileActivityCls = find_class("org.telegram.ui.ProfileActivity")
                        BundleCls = find_class("android.os.Bundle")
                        if ProfileActivityCls is not None and BundleCls is not None:
                            args = BundleCls()
                            args.putLong("user_id", jlong(_uid))
                            frag.presentFragment(ProfileActivityCls(args))
                            return
                    if _un and mc is not None:
                        mc.openByUserName(_un, frag, jint(1))
                        return
                    if _uid is not None and _uid > 0:
                        act = frag.getParentActivity()
                        if act is not None:
                            UriCls = find_class("android.net.Uri")
                            BrowserCls = find_class("org.telegram.messenger.browser.Browser")
                            if UriCls is not None and BrowserCls is not None:
                                _uri = UriCls.Builder().scheme("tg").authority("user").appendQueryParameter("id", str(_uid)).build()
                                BrowserCls.openUrl(act, _uri)
                                return
                except Exception:
                    pass
            circle.setOnClickListener(OnClickListener(_open_user_profile))
        row.addView(circle, LayoutHelper.createLinear(60, 60, Gravity.CENTER_VERTICAL, 0, 0, 14, 0))
        col = LinearLayout(context)
        col.setOrientation(LinearLayout.VERTICAL)
        name_tv = TextView(context)
        name_tv.setText(str(u.get("name") or u.get("id") or "User"))
        name_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18)
        name_tv.setTypeface(AndroidUtilities.bold())
        name_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        name_tv.setSingleLine(True)
        name_tv.setEllipsize(TextUtils.TruncateAt.END)
        col.addView(name_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 3))
        uname = u.get("username") or ""
        if uname:
            utv = TextView(context)
            utv.setText(f"@{uname}")
            utv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            utv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            utv.setSingleLine(True)
            col.addView(utv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 2))
        id_tv = TextView(context)
        id_tv.setText(f"ID: {u.get('id', '')}")
        id_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        id_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        id_tv.setSingleLine(True)
        col.addView(id_tv, LayoutHelper.createLinear(-1, -2))
        row.addView(col, LayoutHelper.createLinear(0, -2, 1.0))
        if bot_id is not None and uid_k is not None:
            chat_btn = FrameLayout(context)
            ch_bg = GradientDrawable()
            ch_bg.setShape(GradientDrawable.OVAL)
            try:
                ch_col = Theme.getColor(Theme.key_featuredStickers_addButton)
            except Exception:
                ch_col = 0xFF33A8E6
            ch_bg.setColor(ch_col)
            try:
                ch_ripple = ColorStateList.valueOf(Color.parseColor("#40FFFFFF"))
                chat_btn.setBackground(RippleDrawable(ch_ripple, ch_bg, None))
            except Exception:
                chat_btn.setBackground(ch_bg)
            ch_iv = ImageView(context)
            try:
                ch_rid = getattr(R_tg.drawable, 'msg_discussion', 0)
                if ch_rid:
                    ch_iv.setImageResource(ch_rid)
                    ch_iv.setColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN)
                    ch_iv.setScaleType(ImageView.ScaleType.FIT_CENTER)
            except Exception:
                pass
            chat_btn.addView(ch_iv, LayoutHelper.createFrame(22, 22, Gravity.CENTER))
            chat_btn.setOnClickListener(OnClickListener(lambda v, b=bot_id, uk=uid_k: self._open_bot_user_chat(b, uk)))
            row.addView(chat_btn, LayoutHelper.createLinear(46, 46, Gravity.CENTER_VERTICAL, 12, 0, 0, 0))
        card.addView(row, LayoutHelper.createLinear(-1, -2))
        if bot_id is not None and uid_k is not None:
            HorizontalScrollViewCls = find_class("android.widget.HorizontalScrollView")
            def _make_user_pill(label, icon_name=None, is_red=False, on_tap=None):
                btn_wrap = LinearLayout(context)
                btn_wrap.setOrientation(LinearLayout.HORIZONTAL)
                btn_wrap.setGravity(Gravity.CENTER)
                btn_wrap.setPadding(dp(14), dp(8), dp(14), dp(8))
                try:
                    bg_col = Theme.getColor(Theme.key_text_RedRegular) if is_red else Theme.getColor(Theme.key_featuredStickers_addButton)
                except Exception:
                    bg_col = Color.parseColor("#E53935") if is_red else Color.parseColor("#2196F3")
                try:
                    btn_bg = GradientDrawable()
                    btn_bg.setCornerRadius(dp(18))
                    btn_bg.setColor(bg_col)
                    ripple = ColorStateList.valueOf(Color.parseColor("#40FFFFFF"))
                    btn_wrap.setBackground(RippleDrawable(ripple, btn_bg, None))
                except Exception:
                    pbg = GradientDrawable()
                    pbg.setCornerRadius(dp(18))
                    pbg.setColor(bg_col)
                    btn_wrap.setBackground(pbg)
                if icon_name:
                    try:
                        rid = getattr(R_tg.drawable, icon_name, 0)
                        if rid:
                            iv_p = ImageView(context)
                            iv_p.setImageResource(rid)
                            iv_p.setColorFilter(Color.WHITE, PorterDuff.Mode.SRC_IN)
                            iv_p.setScaleType(ImageView.ScaleType.FIT_CENTER)
                            btn_wrap.addView(iv_p, LayoutHelper.createLinear(18, 18, Gravity.CENTER_VERTICAL, 0, 0, 6, 0))
                    except Exception:
                        pass
                tv = TextView(context)
                tv.setText(str(label))
                tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13)
                try:
                    tv.setTypeface(AndroidUtilities.getTypeface("fonts/rmedium.ttf"))
                except Exception:
                    tv.setTypeface(AndroidUtilities.bold())
                tv.setTextColor(Color.WHITE)
                tv.setSingleLine(True)
                btn_wrap.addView(tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
                if on_tap:
                    btn_wrap.setOnClickListener(OnClickListener(on_tap))
                return btn_wrap

            def _wrap_hscroll(row_view, top_margin_dp):
                if HorizontalScrollViewCls is not None:
                    hsv = HorizontalScrollViewCls(context)
                    hsv.setHorizontalScrollBarEnabled(False)
                    hsv.setFillViewport(True)
                    try:
                        hsv.setHorizontalFadingEdgeEnabled(True)
                        hsv.setFadingEdgeLength(dp(16))
                    except Exception:
                        pass
                    hsv.addView(row_view, FrameLayout.LayoutParams(-2, -2))
                    card.addView(hsv, LayoutHelper.createLinear(-1, -2, 0, top_margin_dp, 0, 0))
                else:
                    card.addView(row_view, LayoutHelper.createLinear(-1, -2, 0, top_margin_dp, 0, 0))

            if not is_custom_py:
                r1 = LinearLayout(context)
                r1.setOrientation(LinearLayout.HORIZONTAL)
                r1.setGravity(Gravity.LEFT | Gravity.CENTER_VERTICAL)
                r1.addView(
                    _make_user_pill(self._t('stats_btn_table'), icon_name='msg_list', on_tap=lambda v, b=bot_id, uk=uid_k: self._pick_user_cell_to_edit(b, uk)),
                    LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 8, 0)
                )
                r1.addView(
                    _make_user_pill(self._t('stats_btn_states'), icon_name='msg_settings', on_tap=lambda v, b=bot_id, uk=uid_k: self._show_user_states_sheet(b, uk)),
                    LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 8, 0)
                )
                r1.addView(
                    _make_user_pill(self._t('stats_btn_vars'), icon_name='msg_edit', on_tap=lambda v, b=bot_id, uk=uid_k: self._show_user_vars_sheet(b, uk)),
                    LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 0, 0)
                )
                _wrap_hscroll(r1, 12)

            r2 = LinearLayout(context)
            r2.setOrientation(LinearLayout.HORIZONTAL)
            r2.setGravity(Gravity.LEFT | Gravity.CENTER_VERTICAL)
            is_blk = bool(u.get("blocked", False))
            uname_disp = u.get('name') or uid_k
            if is_blk:
                r2.addView(
                    _make_user_pill(self._t('unblock_user'), icon_name='msg_block', is_red=False, on_tap=lambda v, b=bot_id, uk=uid_k, un=uname_disp: self._confirm_unblock_user(b, uk, un)),
                    LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 8, 0)
                )
            else:
                r2.addView(
                    _make_user_pill(self._t('block_user'), icon_name='msg_block', is_red=True, on_tap=lambda v, b=bot_id, uk=uid_k, un=uname_disp: self._confirm_block_user(b, uk, un)),
                    LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 8, 0)
                )
            r2.addView(
                _make_user_pill(self._t('delete'), icon_name='msg_delete', is_red=True, on_tap=lambda v, b=bot_id, uk=uid_k, un=uname_disp: self._confirm_delete_user(b, uk, un)),
                LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL, 0, 0, 0, 0)
            )
            _wrap_hscroll(r2, 8)
        return card
