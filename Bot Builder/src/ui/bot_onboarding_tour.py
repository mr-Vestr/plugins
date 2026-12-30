from ..core.deps import *


class _Bot_Ui_bot_onboarding_tour_70Mixin:
    def _tour_steps_for_kind(self, kind):
        common_head = [
            {"tag": "bb_tour_info", "match_key": None, "title_key": "tour_info_title", "desc_key": "tour_info_desc"},
            {"tag": "bb_tour_token", "match_key": None, "title_key": "tour_token_title", "desc_key": "tour_token_desc"},
            {"tag": "bb_tour_open", "match_key": None, "title_key": "tour_open_title", "desc_key": "tour_open_desc"},
            {"tag": "bb_tour_controls", "match_key": None, "title_key": "tour_controls_title", "desc_key": "tour_controls_desc"},
        ]
        common_tail = [
            {"tag": None, "match_key": "log_file", "title_key": "log_file", "desc_key": "tour_logs_desc"},
            {"tag": None, "match_key": "export_bot", "title_key": "export_bot", "desc_key": "tour_export_desc"},
        ]
        if kind == "custom":
            middle = [
                {"tag": None, "match_key": "source_code_menu", "title_key": "source_code_menu", "desc_key": "tour_source_code_desc"},
                {"tag": None, "match_key": "libraries_menu", "title_key": "libraries_menu", "desc_key": "tour_libraries_desc"},
                {"tag": None, "match_key": "bot_files_and_db", "title_key": "bot_files_and_db", "desc_key": "tour_files_db_desc"},
            ]
            outro = [
                {"tag": None, "match_key": None, "centered": True, "title_key": "tour_summary_cus_1_title", "desc_key": "tour_summary_cus_1_desc"},
                {"tag": None, "match_key": None, "centered": True, "title_key": "tour_summary_cus_2_title", "desc_key": "tour_summary_cus_2_desc"},
            ]
        else:
            middle = [
                {"tag": None, "match_key": "triggers_menu", "title_key": "triggers_menu", "desc_key": "tour_triggers_desc"},
                {"tag": None, "match_key": "messages_menu", "title_key": "messages_menu", "desc_key": "tour_messages_desc"},
                {"tag": None, "match_key": "processors_menu", "title_key": "processors_menu", "desc_key": "tour_processors_desc"},
                {"tag": None, "match_key": "broadcasts_menu", "title_key": "broadcasts_menu", "desc_key": "tour_broadcasts_desc"},
            ]
            outro = [
                {"tag": None, "match_key": None, "centered": True, "title_key": "tour_summary_reg_1_title", "desc_key": "tour_summary_reg_1_desc"},
                {"tag": None, "match_key": None, "centered": True, "title_key": "tour_summary_reg_2_title", "desc_key": "tour_summary_reg_2_desc"},
                {"tag": None, "match_key": None, "centered": True, "title_key": "tour_summary_reg_3_title", "desc_key": "tour_summary_reg_3_desc"},
            ]
        return common_head + middle + common_tail + outro

    def _tour_find_view_by_tag(self, root, tag, depth=0):
        if root is None or depth > 16:
            return None
        try:
            t_val = root.getTag()
            if t_val is not None and str(t_val) == str(tag):
                if int(root.getVisibility()) == View.VISIBLE:
                    return root
        except Exception:
            pass
        try:
            if hasattr(root, "getChildCount"):
                cnt = int(root.getChildCount())
                for i in range(cnt):
                    found = self._tour_find_view_by_tag(root.getChildAt(i), tag, depth + 1)
                    if found is not None:
                        return found
        except Exception:
            pass
        return None

    def _tour_view_contains_text(self, node, target_text, depth=0):
        if node is None or depth > 7:
            return False
        try:
            if hasattr(node, "getText"):
                tv_txt = node.getText()
                if tv_txt is not None and str(tv_txt).strip() == target_text:
                    return True
        except Exception:
            pass
        try:
            if hasattr(node, "getChildCount"):
                cnt = int(node.getChildCount())
                for i in range(cnt):
                    if self._tour_view_contains_text(node.getChildAt(i), target_text, depth + 1):
                        return True
        except Exception:
            pass
        return False

    def _tour_find_row_view(self, list_view, target_text):
        if list_view is None or not target_text:
            return None
        t_clean = str(target_text).strip()
        try:
            cnt = int(list_view.getChildCount())
            for i in range(cnt):
                row = list_view.getChildAt(i)
                if row is not None and self._tour_view_contains_text(row, t_clean):
                    return row
        except Exception:
            pass
        return None

    def _tour_find_matching_rows(self, list_view, target_text):
        found = []
        if list_view is None or not target_text:
            return found
        t_clean = str(target_text).strip()
        try:
            cnt = int(list_view.getChildCount())
            for i in range(cnt):
                row = list_view.getChildAt(i)
                if row is not None and self._tour_view_contains_text(row, t_clean):
                    pos = -1
                    try:
                        if hasattr(list_view, "getChildAdapterPosition"):
                            pos = int(list_view.getChildAdapterPosition(row))
                    except Exception:
                        pass
                    found.append((row, pos, i))
        except Exception:
            pass
        return found

    def _tour_click_recycler_row(self, lv, row, pos):
        if lv is None or row is None:
            return False
        if pos < 0:
            try:
                if hasattr(lv, "getChildAdapterPosition"):
                    pos = int(lv.getChildAdapterPosition(row))
            except Exception:
                pass
        listener = None
        if hasattr(lv, "getOnItemClickListener"):
            try:
                listener = lv.getOnItemClickListener()
            except Exception:
                pass
        if listener is None:
            target_names = ("onItemClickListener", "onItemClickListenerExtended", "mOnItemClickListener")
            try:
                cls = lv.getClass()
                while cls is not None:
                    for f in cls.getDeclaredFields():
                        if str(f.getName()) in target_names:
                            try:
                                f.setAccessible(True)
                                cand = f.get(lv)
                                if cand is not None:
                                    listener = cand
                                    break
                            except Exception:
                                pass
                    if listener is not None:
                        break
                    cls = cls.getSuperclass()
            except Exception:
                pass
        if listener is not None and pos >= 0:
            try:
                listener.onItemClick(row, jint(pos), float(row.getWidth() / 2.0), float(row.getHeight() / 2.0))
                return True
            except Exception:
                try:
                    listener.onItemClick(row, jint(pos))
                    return True
                except Exception:
                    pass
        try:
            SystemClock = find_class("android.os.SystemClock")
            if SystemClock is not None:
                now = SystemClock.uptimeMillis()
                cx = float(row.getLeft() + row.getWidth() / 2.0)
                cy = float(row.getTop() + row.getHeight() / 2.0)
                ev_down = MotionEvent.obtain(now, now, jint(MotionEvent.ACTION_DOWN), cx, cy, jint(0))
                ev_up = MotionEvent.obtain(now, now + jlong(25), jint(MotionEvent.ACTION_UP), cx, cy, jint(0))
                r_down = bool(lv.dispatchTouchEvent(ev_down))
                r_up = bool(lv.dispatchTouchEvent(ev_up))
                ev_down.recycle()
                ev_up.recycle()
                if r_down or r_up:
                    return True
        except Exception:
            pass
        try:
            return bool(row.performClick())
        except Exception:
            return False

    def _tour_find_adapter_pos(self, frag, target_text):
        if frag is None or not target_text:
            return -1
        t_clean = str(target_text).strip()
        try:
            lv = get_private_field(frag, "listView")
            if lv is None:
                return -1
            adapter = lv.getAdapter()
            if adapter is None:
                return -1
            items = None
            for fname in ("items", "listItems", "uItems"):
                cand = get_private_field(adapter, fname)
                if cand is not None:
                    items = cand
                    break
            if items is None:
                for fname in ("items", "listItems"):
                    cand = get_private_field(frag, fname)
                    if cand is not None:
                        items = cand
                        break
            if items is not None and hasattr(items, "size"):
                for i in range(int(items.size())):
                    it = items.get(i)
                    if it is None:
                        continue
                    v = getattr(it, "text", None)
                    if v is not None and str(v).strip() == t_clean:
                        return i
                    for attr in ("settingItem", "object"):
                        obj = getattr(it, attr, None)
                        if obj is not None:
                            ov = getattr(obj, "text", None)
                            if ov is not None and str(ov).strip() == t_clean:
                                return i
        except Exception:
            pass
        return -1

    def _tour_is_on_bot_settings_screen(self, frag):
        try:
            fview = frag.getFragmentView() if (frag and hasattr(frag, "getFragmentView")) else None
            if fview is not None and self._tour_find_view_by_tag(fview, "bb_tour_info") is not None:
                return True
            lv = get_private_field(frag, "listView") if frag else None
            if lv is not None:
                for key in ("export_bot", "source_code_menu", "messages_menu"):
                    txt = str(self._t(key) or "").strip()
                    if txt and self._tour_find_row_view(lv, txt) is not None:
                        return True
        except Exception:
            pass
        return False

    def _tour_get_status_bar_h(self, act):
        try:
            res = act.getResources()
            rid = res.getIdentifier("status_bar_height", "dimen", "android")
            if rid > 0:
                return int(res.getDimensionPixelSize(rid))
        except Exception:
            pass
        return AndroidUtilities.dp(24)

    def _tour_get_nav_bar_h(self, act):
        try:
            res = act.getResources()
            rid = res.getIdentifier("navigation_bar_height", "dimen", "android")
            if rid > 0:
                return int(res.getDimensionPixelSize(rid))
        except Exception:
            pass
        return AndroidUtilities.dp(16)

    def _maybe_start_first_bot_tour(self, bot_id, kind="regular"):
        try:
            key = "tour_done_custom" if kind == "custom" else "tour_done_regular"
            if bool(self.get_setting(key, False)):
                return
            self.set_setting(key, True, reload_settings=False)
            run_on_ui_thread(lambda b=bot_id, k=kind: self._open_bot_settings_for_tour(b, k, attempt=0), 600)
        except Exception:
            pass

    def _tour_open_bot_settings_direct(self, frag, bot_id):
        try:
            Arrays = find_class("java.util.Arrays")
            PyObjectCls = jclass("com.chaquo.python.PyObject")
            javaPlugin = PluginsController.getInstance().plugins.get(str(self.id))
            engine = PluginsController.getEngines().get("python")
            if javaPlugin is None or engine is None or Arrays is None or PyObjectCls is None:
                return False
            sub_cb = lambda b_id=bot_id: self.create_bot_settings_submenu(b_id)
            raw_items = sub_cb()
            if not raw_items:
                return False
            py_array = jarray(PyObjectCls)(raw_items)
            java_list = Arrays.asList(py_array)
            java_items = engine.parsePySettingDefinitions(java_list)
            if java_items is None or java_items.isEmpty():
                return False
            title = str(self._t('bot_settings') or "Bot Settings")
            activity = PluginSettingsActivity(javaPlugin, title, java_items, sub_cb)
            frag.presentFragment(activity)
            return True
        except Exception:
            return False

    def _open_bot_settings_for_tour(self, bot_id, kind="regular", attempt=0):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if frag is None or act is None:
                if attempt < 4:
                    run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._open_bot_settings_for_tour(b, k, a), 300)
                return

            self._current_bot_id = bot_id

            if self._tour_is_on_bot_settings_screen(frag):
                run_on_ui_thread(lambda b=bot_id, k=kind: self._start_bot_settings_tour(b, k), 250)
                return

            if self._tour_open_bot_settings_direct(frag, bot_id):
                run_on_ui_thread(lambda b=bot_id, k=kind: self._verify_and_start_tour(b, k, attempt=0), 420)
                return

            lv = get_private_field(frag, "listView")
            bot_settings_txt = str(self._t('bot_settings') or "").strip()
            bots = self._load_bots()
            bot_idx = -1
            for i, b in enumerate(bots):
                if str(b.get("id")) == str(bot_id):
                    bot_idx = i
                    break
            matches = self._tour_find_matching_rows(lv, bot_settings_txt)
            if matches:
                row, pos, _ = matches[bot_idx] if (0 <= bot_idx < len(matches)) else matches[-1]
                if self._tour_click_recycler_row(lv, row, pos):
                    run_on_ui_thread(lambda b=bot_id, k=kind: self._verify_and_start_tour(b, k, attempt=0), 500)
                    return

            ctor_txt = str(self._t('bot_constructor') or "").strip()
            ctor_matches = self._tour_find_matching_rows(lv, ctor_txt)
            if ctor_matches:
                row, pos, _ = ctor_matches[0]
                if self._tour_click_recycler_row(lv, row, pos):
                    run_on_ui_thread(lambda b=bot_id, k=kind: self._open_bot_settings_from_list_then_tour(b, k, attempt=0), 250)
                    return

            if attempt < 2 and lv is not None:
                run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._open_bot_settings_for_tour(b, k, a), 250)
                return

            plugin = PluginsController.getInstance().plugins.get(str(self.id))
            if plugin is None:
                return
            frag.presentFragment(PluginSettingsActivity(plugin), False)
            run_on_ui_thread(lambda b=bot_id, k=kind: self._step_click_ctor_then_bot_settings(b, k, attempt=0), 180)
        except Exception:
            pass

    def _step_click_ctor_then_bot_settings(self, bot_id, kind, attempt=0):
        try:
            frag = get_last_fragment()
            lv = get_private_field(frag, "listView") if frag else None
            if lv is None:
                if attempt < 5:
                    run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._step_click_ctor_then_bot_settings(b, k, a), 200)
                return
            ctor_txt = str(self._t('bot_constructor') or "").strip()
            matches = self._tour_find_matching_rows(lv, ctor_txt)
            if matches:
                row, pos, _ = matches[0]
                if self._tour_click_recycler_row(lv, row, pos):
                    run_on_ui_thread(lambda b=bot_id, k=kind: self._open_bot_settings_from_list_then_tour(b, k, attempt=0), 220)
                    return
            if attempt < 5:
                run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._step_click_ctor_then_bot_settings(b, k, a), 180)
        except Exception:
            pass

    def _open_bot_settings_from_list_then_tour(self, bot_id, kind, attempt=0):
        try:
            frag = get_last_fragment()
            if self._tour_is_on_bot_settings_screen(frag):
                self._start_bot_settings_tour(bot_id, kind)
                return
            lv = get_private_field(frag, "listView") if frag else None
            if lv is None:
                if attempt < 5:
                    run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._open_bot_settings_from_list_then_tour(b, k, a), 220)
                return
            bot_settings_txt = str(self._t('bot_settings') or "").strip()
            bots = self._load_bots()
            bot_idx = -1
            for i, b in enumerate(bots):
                if str(b.get("id")) == str(bot_id):
                    bot_idx = i
                    break
            matches = self._tour_find_matching_rows(lv, bot_settings_txt)
            if matches:
                row, pos, _ = matches[bot_idx] if (0 <= bot_idx < len(matches)) else matches[-1]
                if self._tour_click_recycler_row(lv, row, pos):
                    run_on_ui_thread(lambda b=bot_id, k=kind: self._verify_and_start_tour(b, k, attempt=0), 420)
                    return
            if attempt < 5:
                run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._open_bot_settings_from_list_then_tour(b, k, a), 250)
        except Exception:
            pass

    def _verify_and_start_tour(self, bot_id, kind, attempt=0):
        try:
            frag = get_last_fragment()
            if self._tour_is_on_bot_settings_screen(frag):
                self._start_bot_settings_tour(bot_id, kind)
                return
            if attempt < 5:
                run_on_ui_thread(lambda b=bot_id, k=kind, a=attempt + 1: self._verify_and_start_tour(b, k, a), 250)
                return
            self._start_bot_settings_tour(bot_id, kind)
        except Exception:
            pass

    def _show_replay_tour_picker(self):
        try:
            bots = self._load_bots()
            reg_bots = [b for b in bots if b.get("bot_type") != "custom_python"]
            cus_bots = [b for b in bots if b.get("bot_type") == "custom_python"]
            options_meta = [
                ("regular", reg_bots),
                ("custom", cus_bots),
            ]
            options = [
                (self._t('tour_kind_regular'), str(len(reg_bots)), "1"),
                (self._t('tour_kind_custom'), str(len(cus_bots)), "2"),
            ]

            def _on_pick(pos):
                if pos < 0 or pos >= len(options_meta):
                    return
                k, m = options_meta[pos]
                if not m:
                    flag_key = "tour_done_custom" if k == "custom" else "tour_done_regular"
                    self.set_setting(flag_key, False, reload_settings=False)
                    run_on_ui_thread(lambda kk=k: BulletinHelper.show_info(
                        self._t('tour_no_bot_custom' if kk == "custom" else 'tour_no_bot_regular')
                    ))
                    return
                target_bid = m[0].get("id")
                run_on_ui_thread(lambda b=target_bid, kk=k: self._open_bot_settings_for_tour(b, kk, attempt=0), 220)

            self._show_templates_action_sheet(
                self._t('tour_replay_title'),
                options,
                _on_pick,
                subtitle=self._t('tour_replay_subtitle'),
            )
        except Exception:
            pass

    def _start_bot_settings_tour(self, bot_id, kind="regular"):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act or not frag:
                return
            steps = self._tour_steps_for_kind(kind)
            if not steps:
                return
            dp = AndroidUtilities.dp
            DialogCls = find_class("android.app.Dialog")
            WindowManagerLP = find_class("android.view.WindowManager$LayoutParams")
            ColorDrawableCls = find_class("android.graphics.drawable.ColorDrawable")
            if DialogCls is None or WindowManagerLP is None:
                return
            dlg = DialogCls(act, 16973840)
            win = dlg.getWindow()
            if win is not None:
                try:
                    if ColorDrawableCls is not None:
                        win.setBackgroundDrawable(ColorDrawableCls(0))
                    win.clearFlags(WindowManagerLP.FLAG_DIM_BEHIND)
                    win.addFlags(WindowManagerLP.FLAG_LAYOUT_IN_SCREEN)
                    win.setLayout(-1, -1)
                except Exception:
                    pass
            dlg.setCancelable(True)
            dlg.setCanceledOnTouchOutside(False)
            root = FrameLayout(act)
            root.setAlpha(0.0)
            dim_color = Color.argb(0xB8, 0, 0, 0)
            try:
                accent_color = Theme.getColor(Theme.key_featuredStickers_addButton)
            except Exception:
                accent_color = Color.parseColor("#33A8E6")
            try:
                card_bg_color = Theme.getColor(Theme.key_dialogBackground)
                title_color = Theme.getColor(Theme.key_dialogTextBlack)
                desc_color = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText)
                btn_text_color = Theme.getColor(Theme.key_featuredStickers_buttonText)
            except Exception:
                card_bg_color = Color.parseColor("#1E1E1E")
                title_color = Color.WHITE
                desc_color = Color.parseColor("#BBBBBB")
                btn_text_color = Color.WHITE
            dim_top = View(act)
            dim_bot = View(act)
            dim_left = View(act)
            dim_right = View(act)
            for dv in (dim_top, dim_bot, dim_left, dim_right):
                dv.setBackgroundColor(dim_color)
                dv.setClickable(True)
                root.addView(dv, FrameLayout.LayoutParams(0, 0))
            ring = View(act)
            ring_bg = GradientDrawable()
            ring_bg.setShape(GradientDrawable.RECTANGLE)
            ring_bg.setCornerRadius(dp(14))
            ring_bg.setColor(0x00000000)
            ring_bg.setStroke(dp(2.5), accent_color)
            ring.setBackground(ring_bg)
            root.addView(ring, FrameLayout.LayoutParams(0, 0))
            counter_tv = TextView(act)
            counter_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            counter_tv.setGravity(Gravity.CENTER)
            counter_tv.setPadding(dp(16), dp(6), dp(16), dp(6))
            try:
                counter_tv.setTypeface(AndroidUtilities.bold())
            except Exception:
                pass
            counter_tv.setTextColor(Color.WHITE)
            c_bg = GradientDrawable()
            c_bg.setShape(GradientDrawable.RECTANGLE)
            c_bg.setCornerRadius(dp(16))
            c_bg.setColor(Color.rgb(0x22, 0x22, 0x22))
            c_bg.setStroke(dp(1), Color.rgb(0x46, 0x46, 0x46))
            counter_tv.setBackground(c_bg)
            status_h = self._tour_get_status_bar_h(act)
            root.addView(counter_tv, LayoutHelper.createFrame(-2, -2, Gravity.TOP | Gravity.CENTER_HORIZONTAL, 0, int(status_h / max(1.0, AndroidUtilities.density)) + 12, 0, 0))
            tooltip_card = LinearLayout(act)
            tooltip_card.setOrientation(LinearLayout.VERTICAL)
            tooltip_card.setPadding(dp(18), dp(14), dp(18), dp(14))
            tt_bg = GradientDrawable()
            tt_bg.setShape(GradientDrawable.RECTANGLE)
            tt_bg.setCornerRadius(dp(18))
            tt_bg.setColor(card_bg_color)
            tt_bg.setStroke(max(1, dp(1)), accent_color)
            tooltip_card.setBackground(tt_bg)
            try:
                tooltip_card.setElevation(dp(8))
            except Exception:
                pass
            tt_title = TextView(act)
            tt_title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
            try:
                tt_title.setTypeface(AndroidUtilities.bold())
            except Exception:
                pass
            tt_title.setTextColor(title_color)
            tooltip_card.addView(tt_title, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 4))
            tt_desc = TextView(act)
            tt_desc.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            tt_desc.setTextColor(desc_color)
            try:
                tt_desc.setLineSpacing(dp(2), 1.12)
            except Exception:
                pass
            tooltip_card.addView(tt_desc, LayoutHelper.createLinear(-1, -2))
            root.addView(tooltip_card, FrameLayout.LayoutParams(-1, -2))
            bottom_bar = LinearLayout(act)
            bottom_bar.setOrientation(LinearLayout.HORIZONTAL)
            bottom_bar.setGravity(Gravity.CENTER_VERTICAL)
            nav_h = self._tour_get_nav_bar_h(act)
            bottom_bar.setPadding(dp(20), dp(10), dp(20), nav_h + dp(14))
            OvershootCls = find_class("android.view.animation.OvershootInterpolator")

            def _attach_press_anim(btn):
                try:
                    TouchIface = find_class("android.view.View$OnTouchListener")
                    if TouchIface is None:
                        return
                    class _TourBtnTouch(dynamic_proxy(TouchIface)):
                        def onTouch(self, v, ev):
                            try:
                                act_code = int(ev.getActionMasked())
                                if act_code == MotionEvent.ACTION_DOWN:
                                    v.animate().cancel()
                                    v.animate().scaleX(0.93).scaleY(0.93).alpha(0.88).setDuration(85).start()
                                elif act_code in (MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL):
                                    v.animate().cancel()
                                    anim = v.animate().scaleX(1.0).scaleY(1.0).alpha(1.0).setDuration(190)
                                    if OvershootCls is not None:
                                        try:
                                            anim.setInterpolator(OvershootCls(float(1.6)))
                                        except Exception:
                                            pass
                                    anim.start()
                            except Exception:
                                pass
                            return False
                    btn.setOnTouchListener(_TourBtnTouch())
                except Exception:
                    pass
            left_btn = TextView(act)
            left_btn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
            left_btn.setGravity(Gravity.CENTER)
            left_btn.setPadding(dp(22), dp(12), dp(22), dp(12))
            try:
                left_btn.setTypeface(AndroidUtilities.bold())
            except Exception:
                pass
            left_btn.setTextColor(Color.WHITE)
            lb_bg = GradientDrawable()
            lb_bg.setShape(GradientDrawable.RECTANGLE)
            lb_bg.setCornerRadius(dp(24))
            lb_bg.setColor(Color.rgb(0x2B, 0x2B, 0x2B))
            lb_bg.setStroke(dp(1), Color.rgb(0x4C, 0x4C, 0x4C))
            left_btn.setBackground(lb_bg)
            _attach_press_anim(left_btn)
            right_btn = TextView(act)
            right_btn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
            right_btn.setGravity(Gravity.CENTER)
            right_btn.setPadding(dp(26), dp(12), dp(26), dp(12))
            try:
                right_btn.setTypeface(AndroidUtilities.bold())
            except Exception:
                pass
            right_btn.setTextColor(btn_text_color)
            rb_bg = GradientDrawable()
            rb_bg.setShape(GradientDrawable.RECTANGLE)
            rb_bg.setCornerRadius(dp(24))
            rb_bg.setColor(accent_color)
            right_btn.setBackground(rb_bg)
            _attach_press_anim(right_btn)
            bottom_bar.addView(left_btn, LayoutHelper.createLinear(0, -2, 1.0, 0, 0, 10, 0))
            bottom_bar.addView(right_btn, LayoutHelper.createLinear(0, -2, 1.0, 10, 0, 0, 0))
            root.addView(bottom_bar, LayoutHelper.createFrame(-1, -2, Gravity.BOTTOM))
            dlg.setContentView(root)
            dlg.show()
            root.animate().alpha(1.0).setDuration(280).start()
            state = {
                "idx": 0, "rect": None, "tt_top": None, "center_top": None,
                "last_view": None,
                "anim": None, "scroll_anim": None,
                "scrolled_logs": False, "closing": False,
            }
            total = len(steps)
            ValueAnimatorCls = find_class("android.animation.ValueAnimator")
            DecelerateCls = find_class("android.view.animation.DecelerateInterpolator")
            AccelDecelCls = find_class("android.view.animation.AccelerateDecelerateInterpolator")
            AnimUpdateIface = find_class("android.animation.ValueAnimator$AnimatorUpdateListener")

            def _get_screen_size():
                sw = int(root.getWidth())
                sh = int(root.getHeight())
                if sw <= 0 or sh <= 0:
                    dm = act.getResources().getDisplayMetrics()
                    sw = int(dm.widthPixels)
                    sh = int(dm.heightPixels)
                return sw, sh

            def _close_tour():
                if state.get("closing"):
                    return
                state["closing"] = True
                for k in ("anim", "scroll_anim"):
                    if state.get(k) is not None:
                        try:
                            state[k].cancel()
                        except Exception:
                            pass
                        state[k] = None
                try:
                    root.animate().cancel()
                    root.animate().alpha(0.0).setDuration(220).start()
                    run_on_ui_thread(lambda: dlg.dismiss(), 230)
                except Exception:
                    try:
                        dlg.dismiss()
                    except Exception:
                        pass

            def _set_rect_layout(sl, st, sr, sb, screen_w, screen_h):
                sl = max(0, int(sl))
                st = max(0, int(st))
                sr = min(screen_w, int(sr))
                sb = min(screen_h, int(sb))
                lp_t = FrameLayout.LayoutParams(screen_w, max(0, st))
                lp_t.leftMargin = 0
                lp_t.topMargin = 0
                dim_top.setLayoutParams(lp_t)
                lp_b = FrameLayout.LayoutParams(screen_w, max(0, screen_h - sb))
                lp_b.leftMargin = 0
                lp_b.topMargin = sb
                dim_bot.setLayoutParams(lp_b)
                lp_l = FrameLayout.LayoutParams(max(0, sl), max(0, sb - st))
                lp_l.leftMargin = 0
                lp_l.topMargin = st
                dim_left.setLayoutParams(lp_l)
                lp_r = FrameLayout.LayoutParams(max(0, screen_w - sr), max(0, sb - st))
                lp_r.leftMargin = sr
                lp_r.topMargin = st
                dim_right.setLayoutParams(lp_r)
                lp_ring = FrameLayout.LayoutParams(max(0, sr - sl), max(0, sb - st))
                lp_ring.leftMargin = sl
                lp_ring.topMargin = st
                ring.setLayoutParams(lp_ring)
                ring.setVisibility(View.VISIBLE)

            def _set_tooltip_top(top_px, screen_w):
                tt_lp = FrameLayout.LayoutParams(screen_w - dp(32), -2)
                tt_lp.leftMargin = dp(16)
                tt_lp.topMargin = int(top_px)
                tooltip_card.setLayoutParams(tt_lp)

            def _measure_local_rect(v):
                loc = jarray(jint)([0, 0])
                rloc = jarray(jint)([0, 0])
                try:
                    v.getLocationOnScreen(loc)
                    root.getLocationOnScreen(rloc)
                except Exception:
                    v.getLocationInWindow(loc)
                    root.getLocationInWindow(rloc)
                l = int(loc[0]) - int(rloc[0])
                t = int(loc[1]) - int(rloc[1])
                w = int(v.getWidth())
                h = int(v.getHeight())
                return l, t, w, h

            def _missing_tag_placeholder_rect(tag, decor_view, screen_w):
                if tag == "bb_tour_open":
                    info_v = self._tour_find_view_by_tag(decor_view, "bb_tour_info")
                    if info_v is not None:
                        il, it, iw, ih = _measure_local_rect(info_v)
                        if iw > 0 and ih > 0:
                            r = screen_w - il
                            return (r - iw, it, r, it + ih)
                elif tag == "bb_tour_token":
                    info_v = self._tour_find_view_by_tag(decor_view, "bb_tour_info")
                    if info_v is not None:
                        il, it, iw, ih = _measure_local_rect(info_v)
                        if iw > 0 and ih > 0:
                            top = it + dp(50)
                            return (il, top, il + iw, top + ih)
                return None

            def _apply_spotlight(l, t, r, b):
                try:
                    screen_w, screen_h = _get_screen_size()
                    pad = dp(5)
                    sl = max(0, l - pad)
                    st = max(0, t - pad)
                    sr = min(screen_w, r + pad)
                    sb = min(screen_h, b + pad)

                    bottom_reserved = nav_h + dp(90)
                    space_below = screen_h - bottom_reserved - sb
                    space_above = st - status_h - dp(56)
                    est_h = int(tooltip_card.getHeight()) or dp(130)
                    if space_below >= dp(135) or space_below >= space_above:
                        target_tt_top = float(min(sb + dp(12), max(status_h + dp(56), screen_h - bottom_reserved - est_h - dp(8))))
                    else:
                        target_tt_top = float(max(status_h + dp(56), st - dp(12) - est_h))

                    if state.get("anim") is not None:
                        try:
                            state["anim"].cancel()
                        except Exception:
                            pass
                        state["anim"] = None

                    prev = state.get("rect")
                    prev_tt_top = state.get("tt_top")
                    target_rect = (float(sl), float(st), float(sr), float(sb))
                    did_anim = False
                    if prev is not None and ValueAnimatorCls is not None and AnimUpdateIface is not None:
                        try:
                            pl, pt, pr, pb = prev
                            p_tt = float(prev_tt_top) if prev_tt_top is not None else target_tt_top
                            va = ValueAnimatorCls.ofFloat(jarray('F')([0.0, 1.0]))
                            va.setDuration(jlong(340))
                            if DecelerateCls is not None:
                                try:
                                    va.setInterpolator(DecelerateCls(float(1.8)))
                                except Exception:
                                    pass

                            def _on_tick(anim):
                                try:
                                    f = float(anim.getAnimatedValue())
                                    cl = pl + (target_rect[0] - pl) * f
                                    ct = pt + (target_rect[1] - pt) * f
                                    cr = pr + (target_rect[2] - pr) * f
                                    cb = pb + (target_rect[3] - pb) * f
                                    ct_top = p_tt + (target_tt_top - p_tt) * f
                                    state["rect"] = (cl, ct, cr, cb)
                                    state["tt_top"] = ct_top
                                    _set_rect_layout(cl, ct, cr, cb, screen_w, screen_h)
                                    _set_tooltip_top(ct_top, screen_w)
                                except Exception:
                                    pass

                            class _TourAnimListener(dynamic_proxy(AnimUpdateIface)):
                                def onAnimationUpdate(self, animation):
                                    _on_tick(animation)

                            va.addUpdateListener(_TourAnimListener())
                            state["anim"] = va
                            va.start()
                            did_anim = True
                        except Exception:
                            pass
                    if not did_anim:
                        state["rect"] = target_rect
                        state["tt_top"] = target_tt_top
                        _set_rect_layout(sl, st, sr, sb, screen_w, screen_h)
                        _set_tooltip_top(target_tt_top, screen_w)
                        tooltip_card.animate().cancel()
                        tooltip_card.setAlpha(0.0)
                        tooltip_card.setTranslationY(float(dp(10)))
                        tooltip_card.animate().alpha(1.0).translationY(0.0).setDuration(260).start()
                except Exception:
                    pass

            def _swap_text_smooth(title_str, desc_str, counter_str):
                try:
                    for tv_el in (tt_title, tt_desc, counter_tv):
                        tv_el.animate().cancel()
                        tv_el.animate().alpha(0.0).setDuration(110).start()
                    def _apply_and_fade_in():
                        try:
                            if state.get("closing"):
                                return
                            tt_title.setText(title_str)
                            tt_desc.setText(desc_str)
                            counter_tv.setText(counter_str)
                            for tv_el in (tt_title, tt_desc, counter_tv):
                                tv_el.animate().cancel()
                                tv_el.setAlpha(0.0)
                                tv_el.animate().alpha(1.0).setDuration(230).start()
                        except Exception:
                            pass
                    run_on_ui_thread(_apply_and_fade_in, 115)
                except Exception:
                    tt_title.setText(title_str)
                    tt_desc.setText(desc_str)
                    counter_tv.setText(counter_str)

            def _render_centered():
                try:
                    if state.get("anim") is not None:
                        try:
                            state["anim"].cancel()
                        except Exception:
                            pass
                        state["anim"] = None
                    screen_w, screen_h = _get_screen_size()
                    dim_top.setLayoutParams(FrameLayout.LayoutParams(screen_w, screen_h))
                    dim_bot.setLayoutParams(FrameLayout.LayoutParams(0, 0))
                    dim_left.setLayoutParams(FrameLayout.LayoutParams(0, 0))
                    dim_right.setLayoutParams(FrameLayout.LayoutParams(0, 0))
                    ring.setVisibility(View.GONE)
                    if state.get("center_top") is None:
                        state["center_top"] = float(max(status_h + dp(64), int((screen_h - dp(190)) * 0.43)))
                    center_top = state["center_top"]
                    prev_tt_top = state.get("tt_top")
                    if prev_tt_top is not None and ValueAnimatorCls is not None and AnimUpdateIface is not None:
                        try:
                            p_tt = float(prev_tt_top)
                            va_c = ValueAnimatorCls.ofFloat(jarray('F')([0.0, 1.0]))
                            va_c.setDuration(jlong(320))
                            if DecelerateCls is not None:
                                try:
                                    va_c.setInterpolator(DecelerateCls(float(1.8)))
                                except Exception:
                                    pass
                            def _on_c_tick(anim):
                                try:
                                    f = float(anim.getAnimatedValue())
                                    ct_top = p_tt + (center_top - p_tt) * f
                                    state["tt_top"] = ct_top
                                    _set_tooltip_top(ct_top, screen_w)
                                except Exception:
                                    pass
                            class _TourCenterAnimListener(dynamic_proxy(AnimUpdateIface)):
                                def onAnimationUpdate(self, animation):
                                    _on_c_tick(animation)
                            va_c.addUpdateListener(_TourCenterAnimListener())
                            state["anim"] = va_c
                            va_c.start()
                        except Exception:
                            state["tt_top"] = center_top
                            _set_tooltip_top(center_top, screen_w)
                    else:
                        state["tt_top"] = center_top
                        _set_tooltip_top(center_top, screen_w)
                    state["rect"] = None
                except Exception:
                    pass

            def _render_step(idx):
                try:
                    if not dlg.isShowing() or state.get("closing"):
                        return
                except Exception:
                    return
                step = steps[idx]
                left_btn.setText(self._t('close') if idx == 0 else self._t('tour_back'))
                right_btn.setText(self._t('tour_done') if idx == total - 1 else self._t('tour_next'))
                new_title = self._t(step["title_key"])
                base_desc = self._t(step["desc_key"])
                new_counter = f"{idx + 1} / {total}"
                cur_frag = get_last_fragment()
                fview = cur_frag.getFragmentView() if (cur_frag and hasattr(cur_frag, "getFragmentView")) else None
                decor = fview if fview is not None else (act.getWindow().getDecorView() if act.getWindow() else None)
                lv = get_private_field(cur_frag, "listView") if cur_frag else None
                final_desc = base_desc
                if not step.get("centered"):
                    if step.get("tag"):
                        probe_v = self._tour_find_view_by_tag(decor, step["tag"])
                        if probe_v is None:
                            tag = step["tag"]
                            note_key = 'tour_missing_open_note' if tag == "bb_tour_open" else ('tour_missing_token_note' if tag == "bb_tour_token" else 'tour_missing_generic_note')
                            final_desc = f"{base_desc}\n\n{self._t(note_key)}"
                if state.get("rect") is None and state.get("tt_top") is None:
                    tt_title.setText(new_title)
                    tt_desc.setText(final_desc)
                    counter_tv.setText(new_counter)
                else:
                    _swap_text_smooth(new_title, final_desc, new_counter)
                if step.get("centered"):
                    _render_centered()
                    return

                def _measure_and_draw(attempt=0):
                    try:
                        if not dlg.isShowing() or state["idx"] != idx or state.get("closing"):
                            return
                        target_view = None
                        if step.get("tag"):
                            target_view = self._tour_find_view_by_tag(decor, step["tag"])
                        elif step.get("match_key"):
                            target_view = self._tour_find_row_view(lv, self._t(step["match_key"]))

                        if target_view is not None:
                            l, t, w, h = _measure_local_rect(target_view)
                            if w > 0 and h > 0:
                                b = t + h
                                if (
                                    attempt == 0
                                    and lv is not None
                                    and step.get("match_key") == "log_file"
                                    and not state.get("scrolled_logs")
                                ):
                                    state["scrolled_logs"] = True
                                    dy = dp(200)
                                    screen_w, screen_h = _get_screen_size()
                                    prev_v = state.get("last_view")
                                    pad = dp(5)
                                    did_smooth_anim = False
                                    if ValueAnimatorCls is not None and AnimUpdateIface is not None:
                                        try:
                                            last_y = {"v": 0.0, "applied": 0}
                                            va_s = ValueAnimatorCls.ofFloat(jarray('F')([0.0, float(dy)]))
                                            va_s.setDuration(jlong(720))
                                            interp_cls = AccelDecelCls if AccelDecelCls is not None else DecelerateCls
                                            if interp_cls is not None:
                                                try:
                                                    va_s.setInterpolator(interp_cls())
                                                except Exception:
                                                    pass
                                            def _on_scroll_tick(anim):
                                                try:
                                                    cur_y = float(anim.getAnimatedValue())
                                                    last_y["v"] = cur_y
                                                    target_applied = int(round(cur_y))
                                                    delta = target_applied - last_y["applied"]
                                                    if delta != 0 and hasattr(lv, "scrollBy"):
                                                        last_y["applied"] = target_applied
                                                        lv.scrollBy(jint(0), jint(delta))
                                                    if prev_v is not None:
                                                        pl, pt, pw, ph = _measure_local_rect(prev_v)
                                                        if pw > 0 and ph > 0:
                                                            new_r = (
                                                                float(max(0, pl - pad)),
                                                                float(max(0, pt - pad)),
                                                                float(min(screen_w, pl + pw + pad)),
                                                                float(min(screen_h, pt + ph + pad)),
                                                            )
                                                            state["rect"] = new_r
                                                            _set_rect_layout(new_r[0], new_r[1], new_r[2], new_r[3], screen_w, screen_h)
                                                except Exception:
                                                    pass
                                            class _TourScrollListener(dynamic_proxy(AnimUpdateIface)):
                                                def onAnimationUpdate(self, animation):
                                                    _on_scroll_tick(animation)
                                            va_s.addUpdateListener(_TourScrollListener())
                                            state["scroll_anim"] = va_s
                                            va_s.start()
                                            did_smooth_anim = True
                                        except Exception:
                                            pass
                                    if not did_smooth_anim:
                                        try:
                                            if hasattr(lv, "smoothScrollBy"):
                                                lv.smoothScrollBy(jint(0), jint(dy))
                                            elif hasattr(lv, "scrollBy"):
                                                lv.scrollBy(jint(0), jint(dy))
                                        except Exception:
                                            pass
                                    run_on_ui_thread(lambda: _measure_and_draw(1), 760)
                                    return
                                state["last_view"] = target_view
                                _apply_spotlight(l, t, l + w, b)
                                return

                        tag = step.get("tag")
                        if tag:
                            state["last_view"] = None
                            screen_w, _ = _get_screen_size()
                            placeholder_rect = _missing_tag_placeholder_rect(tag, decor, screen_w)
                            if placeholder_rect is not None:
                                _apply_spotlight(*placeholder_rect)
                                return
                            _render_centered()
                            return
                        if attempt == 0 and lv is not None:
                            pos = self._tour_find_adapter_pos(cur_frag, self._t(step["match_key"]))
                            if pos >= 0:
                                try:
                                    if hasattr(lv, "scrollToPosition"):
                                        lv.scrollToPosition(pos)
                                except Exception:
                                    pass
                                run_on_ui_thread(lambda: _measure_and_draw(1), 260)
                                return
                        state["last_view"] = None
                        _render_centered()
                    except Exception:
                        pass
                run_on_ui_thread(lambda: _measure_and_draw(0), 60)

            def _on_left(v=None):
                if state["idx"] <= 0:
                    _close_tour()
                else:
                    state["idx"] -= 1
                    _render_step(state["idx"])

            def _on_right(v=None):
                if state["idx"] >= total - 1:
                    _close_tour()
                else:
                    state["idx"] += 1
                    _render_step(state["idx"])

            left_btn.setOnClickListener(OnClickListener(_on_left))
            right_btn.setOnClickListener(OnClickListener(_on_right))
            _render_step(0)
        except Exception:
            pass
