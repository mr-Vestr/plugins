from ..core.deps import *

class _Bot_Ui_show_custom_bot_code_editor_sheet_8Mixin:
    def _show_custom_bot_code_editor_sheet(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            dp = AndroidUtilities.dp
            EditTextCls = find_class("android.widget.EditText")
            InputTypeCls = find_class("android.text.InputType")
            ArrowKeyMM = find_class("android.text.method.ArrowKeyMovementMethod")
            PaintDrawableCls = find_class("android.graphics.drawable.PaintDrawable")
            HorizontalScrollViewCls = find_class("android.widget.HorizontalScrollView")
            sheet = BottomSheet(act, True)
            try:
                if hasattr(sheet, "setCanDismissWithSwipe"):
                    sheet.setCanDismissWithSwipe(False)
            except Exception:
                pass
            try:
                if hasattr(sheet, "setAnimateKeyboard"):
                    sheet.setAnimateKeyboard(True)
            except Exception:
                pass
            try:
                sheet.setBackgroundColor(Theme.getColor(Theme.key_dialogBackground))
            except Exception:
                pass
            initial_code = str(bot.get("custom_code") or "")
            if not initial_code:
                sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                bp = os.path.join(sb_dir, "bot.py")
                if os.path.exists(bp):
                    try:
                        with open(bp, "r", encoding="utf-8", errors="replace") as f:
                            initial_code = f.read()
                    except Exception:
                        pass
            main_container = LinearLayout(act)
            main_container.setOrientation(LinearLayout.VERTICAL)
            main_container.setPadding(dp(20), dp(16), dp(20), dp(12))
            try:
                bg_d = GradientDrawable()
                bg_d.setShape(GradientDrawable.RECTANGLE)
                r20 = float(dp(20))
                bg_d.setCornerRadii(jarray('f')([r20, r20, r20, r20, 0.0, 0.0, 0.0, 0.0]))
                bg_d.setColor(Theme.getColor(Theme.key_dialogBackground))
                main_container.setBackground(bg_d)
            except Exception:
                try:
                    main_container.setBackgroundColor(Theme.getColor(Theme.key_dialogBackground))
                except Exception:
                    pass
            title_view = TextView(act)
            title_view.setText(str(self._t('source_code_menu')))
            try:
                title_view.setTypeface(AndroidUtilities.getTypeface("fonts/rmedium.ttf"))
            except Exception:
                title_view.setTypeface(AndroidUtilities.bold())
            title_view.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20)
            title_view.setGravity(Gravity.CENTER)
            try:
                title_view.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            except Exception:
                pass
            main_container.addView(title_view, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8))
            info_container = LinearLayout(act)
            info_container.setOrientation(LinearLayout.HORIZONTAL)
            info_container.setGravity(Gravity.CENTER)
            def _make_info_tab():
                tab = TextView(act)
                tab.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                tab.setGravity(Gravity.CENTER)
                tab.setPadding(dp(10), dp(4), dp(10), dp(4))
                try:
                    tbg = GradientDrawable()
                    tbg.setShape(GradientDrawable.RECTANGLE)
                    tbg.setCornerRadius(dp(10))
                    tbg.setColor(Theme.getColor(Theme.key_chat_inLoader) & 0x30FFFFFF | 0x10000000)
                    tab.setBackground(tbg)
                    tab.setTextColor(Theme.getColor(Theme.key_dialogTextBlue))
                except Exception:
                    pass
                return tab
            chars_tab = _make_info_tab()
            lines_tab = _make_info_tab()
            bytes_tab = _make_info_tab()
            info_container.addView(chars_tab, LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
            info_container.addView(lines_tab, LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
            info_container.addView(bytes_tab, LayoutHelper.createLinear(-2, -2))
            def _update_info_tabs():
                try:
                    t_s = str(edit_text.getText() or "")
                    cc = len(t_s)
                    lc = t_s.count("\n") + (1 if t_s else 0)
                    bc = len(t_s.encode("utf-8"))
                    chars_tab.setText(self._t('chars_short', count=cc))
                    lines_tab.setText(self._t('lines_short', count=lc))
                    bytes_tab.setText(f"{bc} b" if bc < 1024 else f"{bc // 1024} kb")
                except Exception:
                    pass
            main_container.addView(info_container, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 14))
            input_container = LinearLayout(act)
            input_container.setOrientation(LinearLayout.VERTICAL)
            try:
                input_bg = GradientDrawable()
                input_bg.setShape(GradientDrawable.RECTANGLE)
                input_bg.setCornerRadius(dp(20))
                input_bg.setStroke(dp(2), Theme.getColor(Theme.key_dialogTextBlue))
                input_bg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                input_container.setBackground(input_bg)
            except Exception:
                pass
            input_container.setPadding(dp(4), dp(4), dp(4), dp(4))
            edit_text = EditTextCls(act) if EditTextCls is not None else EditTextBoldCursor(act)
            edit_text.setText(initial_code)
            try:
                edit_text.setInputType(InputTypeCls.TYPE_CLASS_TEXT | InputTypeCls.TYPE_TEXT_FLAG_MULTI_LINE)
            except Exception:
                pass
            edit_text.setHint(self._t('code_editor_hint'))
            edit_text.setMinHeight(dp(40))
            edit_text.setBackground(None)
            edit_text.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            try:
                edit_text.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
                edit_text.setHintTextColor(Theme.getColor(Theme.key_dialogTextGray3))
            except Exception:
                pass
            try:
                edit_text.setHorizontallyScrolling(False)
                edit_text.setSingleLine(False)
                if ArrowKeyMM is not None:
                    edit_text.setMovementMethod(ArrowKeyMM.getInstance())
                if PaintDrawableCls is not None and hasattr(edit_text, "setTextCursorDrawable"):
                    cd = PaintDrawableCls(Theme.getColor(Theme.key_dialogTextLink))
                    cd.setIntrinsicWidth(dp(2))
                    edit_text.setTextCursorDrawable(cd)
            except Exception:
                pass
            edit_text.setPadding(dp(10), dp(12), dp(10), dp(10))
            try:
                TextWatcherCls = find_class("android.text.TextWatcher")
                if TextWatcherCls is not None:
                    class _SrcTW(dynamic_proxy(TextWatcherCls)):
                        def beforeTextChanged(self_w, s, st, c, a): pass
                        def onTextChanged(self_w, s, st, b, c): pass
                        def afterTextChanged(self_w, s): _update_info_tabs()
                    edit_text.addTextChangedListener(_SrcTW())
            except Exception:
                pass
            _update_info_tabs()
            scroll_view = ScrollView(act)
            scroll_view.setVerticalScrollBarEnabled(True)
            try:
                scroll_view.setVerticalFadingEdgeEnabled(True)
                scroll_view.setFadingEdgeLength(dp(18))
                scroll_view.setScrollbarFadingEnabled(False)
            except Exception:
                pass
            try:
                scroll_view.setFillViewport(True)
                scroll_view.setNestedScrollingEnabled(False)
                edit_text.setVerticalScrollBarEnabled(False)
            except Exception:
                pass
            edit_wrapper = FrameLayout(act)
            edit_wrapper.addView(edit_text, FrameLayout.LayoutParams(-1, -2))
            scroll_view.addView(edit_wrapper, FrameLayout.LayoutParams(-1, -2))
            self._attach_keep_scroll_listener(scroll_view, True, always_disallow=True)
            input_container.addView(scroll_view, LinearLayout.LayoutParams(-1, -1))
            main_container.addView(input_container, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1.0))
            spacer = View(act)
            main_container.addView(spacer, LayoutHelper.createLinear(-1, 14))

            def _make_pc_pill(icon_name, label, on_tap):
                btn_frame = FrameLayout(act)
                btn_bg = GradientDrawable()
                btn_bg.setCornerRadius(dp(18))
                try:
                    bg_color = Theme.getColor(Theme.key_chat_inLoader) & 0x20FFFFFF | 0x10000000
                except Exception:
                    bg_color = Color.parseColor("#20888888")
                btn_bg.setColor(bg_color)
                try:
                    ripple_color = ColorStateList.valueOf(Color.parseColor("#40000000"))
                    btn_frame.setBackground(RippleDrawable(ripple_color, btn_bg, None))
                except Exception:
                    btn_frame.setBackground(btn_bg)
                btn_frame.setPadding(dp(12), dp(8), dp(14), dp(8))
                iv = ImageView(act)
                try:
                    iv.setImageResource(getattr(R_tg.drawable, icon_name))
                    iv.setColorFilter(Theme.getColor(Theme.key_dialogTextBlue))
                except Exception:
                    pass
                iv.setScaleType(ImageView.ScaleType.CENTER)
                tv = TextView(act)
                tv.setText(str(label))
                tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
                try:
                    tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlue))
                except Exception:
                    pass
                tv.setGravity(Gravity.CENTER_VERTICAL)
                btn_frame.addView(iv, LayoutHelper.createFrame(24, 24, Gravity.LEFT | Gravity.CENTER_VERTICAL, 0, 0, 8, 0))
                btn_frame.addView(tv, LayoutHelper.createFrame(-2, -2, Gravity.LEFT | Gravity.CENTER_VERTICAL, 30, 0, 0, 0))
                btn_frame.setOnClickListener(OnClickListener(on_tap))
                return btn_frame

            def _do_pick_file(v=None):
                def _on_fp(fp):
                    try:
                        if fp.lower().endswith(".zip"):
                            with zipfile.ZipFile(fp, "r") as zf:
                                names = zf.namelist()
                                cands = [n for n in names if n.lower().endswith(".py") and "/" not in n]
                                if not cands:
                                    cands = [n for n in names if n.lower().endswith((".py", ".js"))]
                                if not cands:
                                    self._show_error_bulletin(self._t('import_invalid_format'))
                                    return
                                txt = zf.read(cands[0]).decode("utf-8", errors="replace")
                        else:
                            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                                txt = f.read()
                        run_on_ui_thread(lambda t=txt: edit_text.setText(t))
                    except Exception as e:
                        self._show_error_bulletin(self._t('import_error'), str(e))
                self._open_system_file_picker(_on_fp)

            def _do_copy(v=None):
                try:
                    txt = str(edit_text.getText() or "")
                    if not txt:
                        return
                    AndroidUtilities.addToClipboard(txt)
                    BulletinHelper.show_success(self._t('copied'))
                except Exception:
                    try:
                        cm = act.getSystemService("clipboard")
                        ClipDataCls = find_class("android.content.ClipData")
                        if cm is not None and ClipDataCls is not None:
                            cm.setPrimaryClip(ClipDataCls.newPlainText("code", str(edit_text.getText() or "")))
                            BulletinHelper.show_success(self._t('copied'))
                    except Exception:
                        pass

            def _do_paste(v=None):
                try:
                    cm = act.getSystemService("clipboard")
                    if cm is not None and cm.hasPrimaryClip():
                        clip = cm.getPrimaryClip()
                        if clip is not None and clip.getItemCount() > 0:
                            t_clip = clip.getItemAt(0).coerceToText(act)
                            if t_clip is not None:
                                edit_text.setText(str(t_clip))
                except Exception:
                    pass

            def _do_clear_confirm(v=None):
                if not str(edit_text.getText() or ""):
                    return
                try:
                    builder = AlertDialogBuilder(act)
                    builder.set_title(self._t('clear_code_title'))
                    builder.set_message(self._t('clear_confirm_message'))
                    def _yes(d, w):
                        try:
                            d.dismiss()
                        except Exception:
                            pass
                        edit_text.setText("")
                    builder.set_positive_button(self._t('clear'), _yes)
                    builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
                    try:
                        builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
                    except Exception:
                        pass
                    builder.show()
                except Exception:
                    edit_text.setText("")
            toolbar = LinearLayout(act)
            toolbar.setOrientation(LinearLayout.HORIZONTAL)
            toolbar.setGravity(Gravity.CENTER)
            toolbar.addView(_make_pc_pill('msg_sendfile', self._t('open_btn'), _do_pick_file), LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
            toolbar.addView(_make_pc_pill('msg_copy', self._t('copy'), _do_copy), LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
            toolbar.addView(_make_pc_pill('msg_log', self._t('paste'), _do_paste), LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 0, 0, 8, 0))
            toolbar.addView(_make_pc_pill('msg_delete', self._t('clear'), _do_clear_confirm), LayoutHelper.createLinear(-2, -2, Gravity.CENTER))
            if HorizontalScrollViewCls is not None:
                hsv = HorizontalScrollViewCls(act)
                hsv.setHorizontalScrollBarEnabled(False)
                hsv.setFillViewport(True)
                try:
                    hsv.setHorizontalFadingEdgeEnabled(True)
                    hsv.setFadingEdgeLength(dp(16))
                except Exception:
                    pass
                hsv.addView(toolbar, FrameLayout.LayoutParams(-2, -2))
                main_container.addView(hsv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 14))
            else:
                main_container.addView(toolbar, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 14))
            send_btn_layout = LinearLayout(act)
            send_btn_layout.setOrientation(LinearLayout.HORIZONTAL)
            send_btn_layout.setGravity(Gravity.CENTER)
            send_btn_text = TextView(act)
            send_btn_text.setText(self._t('save'))
            try:
                send_btn_text.setTypeface(AndroidUtilities.getTypeface("fonts/rmedium.ttf"))
            except Exception:
                send_btn_text.setTypeface(AndroidUtilities.bold())
            send_btn_text.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
            try:
                send_btn_text.setTextColor(Theme.getColor(Theme.key_featuredStickers_buttonText))
            except Exception:
                pass
            send_btn_layout.addView(send_btn_text, LayoutHelper.createLinear(-2, -2))
            send_btn_icon = ImageView(act)
            send_btn_icon.setScaleType(ImageView.ScaleType.CENTER)
            try:
                send_btn_icon.setImageResource(getattr(R_tg.drawable, 'msg_done', 0))
                send_btn_icon.setColorFilter(Theme.getColor(Theme.key_featuredStickers_buttonText))
            except Exception:
                pass
            send_btn_layout.addView(send_btn_icon, LayoutHelper.createLinear(24, 24, Gravity.CENTER, 8, 0, 0, 0))
            send_btn = FrameLayout(act)
            send_btn.addView(send_btn_layout, LayoutHelper.createFrame(-2, -2, Gravity.CENTER))
            btn_bg = GradientDrawable()
            btn_bg.setShape(GradientDrawable.RECTANGLE)
            btn_bg.setCornerRadius(dp(28))
            try:
                btn_bg.setColor(Theme.getColor(Theme.key_featuredStickers_addButton))
            except Exception:
                btn_bg.setColor(Theme.getColor(Theme.key_dialogTextBlue))
            send_btn.setBackground(btn_bg)
            send_btn.setPadding(dp(24), dp(16), dp(24), dp(16))

            def _on_save_code(v=None):
                new_code = str(edit_text.getText() or "")
                try:
                    AndroidUtilities.hideKeyboard(edit_text)
                except Exception:
                    pass
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
                os.makedirs(deps_dir, exist_ok=True)
                tok_m = re.search(r"(\d{5,15}:[A-Za-z0-9_-]{20,65})", new_code)
                new_tok = tok_m.group(1) if tok_m else ""
                old_tok = str(bot.get("token") or "").strip()
                def _upd(b):
                    b["custom_code"] = new_code
                    if new_tok and new_tok != old_tok:
                        b["token"] = new_tok
                self._update_bot(bot_id, _upd)
                try:
                    with open(os.path.join(sb_dir, "bot.py"), "w", encoding="utf-8") as f:
                        f.write(new_code)
                except Exception:
                    pass
                self._bot_log(bot_id, "INFO", "Custom bot source code updated")
                run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('source_code_saved')))
                if new_tok and new_tok != old_tok:
                    def _sync_tok():
                        enrich_sheet_ref = [None]
                        enrich_done_ref = [False]
                        def _show_enrich_sheet():
                            try:
                                frag_e = get_last_fragment()
                                act_e = frag_e.getParentActivity() if frag_e else None
                                if not act_e:
                                    return
                                sh_e, out_e, _ = self._picker_sheet_container(
                                    act_e, frag_e, self._t('create_bot_title'), self._t('loading_bot_data'), ("UtyaDuck/16", 16)
                                )
                                base_lt = str(self._t('loading_bot_data') or "Loading...").rstrip(".")
                                lbox_e, ltv_e = self._create_lush_loading_card(act_e, base_lt)
                                out_e.addView(lbox_e, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 18))
                                enrich_sheet_ref[0] = sh_e
                                self._attach_bg_dismiss_listener(sh_e, enrich_done_ref, lambda: run_on_ui_thread(_show_enrich_sheet))
                                self._picker_show_animated(sh_e, out_e)
                                step_e = [0]
                                def _pulse_e():
                                    try:
                                        if not sh_e.isShowing():
                                            return
                                    except Exception:
                                        return
                                    step_e[0] += 1
                                    try:
                                        ltv_e.setText(base_lt + ("." * ((step_e[0] % 3) + 1)))
                                    except Exception:
                                        pass
                                    AndroidUtilities.runOnUIThread(Runnable(_pulse_e), 400)
                                AndroidUtilities.runOnUIThread(Runnable(_pulse_e), 400)
                            except Exception:
                                pass
                        def _close_enrich_sheet():
                            try:
                                enrich_done_ref[0] = True
                                if enrich_sheet_ref[0] is not None:
                                    enrich_sheet_ref[0].dismiss()
                                    enrich_sheet_ref[0] = None
                            except Exception:
                                pass
                        try:
                            b_cur = self._get_bot(bot_id)
                            if not b_cur:
                                return
                            run_on_ui_thread(_show_enrich_sheet)
                            b_tmp = dict(b_cur)
                            b_tmp["token"] = new_tok
                            self._enrich_bot_from_token(new_tok, bot_id, b_tmp)
                            def _apply_tok(b_dst):
                                for _k in ("token", "name", "username", "tg_id", "avatar_path"):
                                    if b_tmp.get(_k):
                                        b_dst[_k] = b_tmp[_k]
                            self._update_bot(bot_id, _apply_tok)
                            self._reload_ui()
                        except Exception as _te:
                            self._bot_log(bot_id, "WARN", f"Token sync failed: {_te}")
                        finally:
                            run_on_ui_thread(_close_enrich_sheet)
                    threading.Thread(target=_sync_tok, daemon=True).start()
                try:
                    missing_pkgs = self._detect_missing_pkgs_for_code(new_code, deps_dir)
                    if missing_pkgs:
                        self._install_packages_with_sheet(missing_pkgs, deps_dir, bot_id=bot_id)
                except Exception as _de:
                    self._bot_log(bot_id, "WARN", f"Dependency scan failed: {_de}")

            send_btn.setOnClickListener(OnClickListener(_on_save_code))
            main_container.addView(send_btn, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 4))
            sheet.setCustomView(main_container)
            sheet.show()
        except Exception as ed_e:
            self._show_error_bulletin("Editor error", str(ed_e))
