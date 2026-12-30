from ..core.deps import *

class _Bot_Ui_open_file_picker_attach_alert_45Mixin:
    def _open_file_picker_attach_alert(self, on_files, documents_only=False, on_text_file=None):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not frag or not act:
                return False
            CAA = find_class("org.telegram.ui.Components.ChatAttachAlert")
            CAADel = find_class("org.telegram.ui.Components.ChatAttachAlert$ChatAttachViewDelegate")
            if CAA is None or CAADel is None:
                return False
            prov = frag.getResourceProvider() if hasattr(frag, "getResourceProvider") else None
            try:
                MC = find_class("org.telegram.messenger.MediaController")
                if MC is not None:
                    cur_all = getattr(MC, "allMediaAlbumEntry", None)
                    if cur_all is None or not getattr(cur_all, "photos", None):
                        MC.getInstance().loadGalleryPhotosAlbums(0)
            except Exception:
                pass
            alert = None
            for args in [(act, frag, False, False), (act, frag, False, False, prov), (act, frag)]:
                try:
                    alert = CAA(*args)
                    break
                except Exception:
                    continue
            if alert is None:
                return False

            is_dismissing = [False]
            class _PickDel(dynamic_proxy(CAADel)):
                def didPressedButton(self_d, *args):
                    p_paths = []
                    d_paths = []
                    try:
                        pl = alert.getPhotoLayout()
                        if pl is not None and hasattr(pl, "getSelectedPhotos"):
                            sel = pl.getSelectedPhotos()
                            if sel is not None:
                                it = sel.values().iterator()
                                while it.hasNext():
                                    entry = it.next()
                                    p = getattr(entry, "path", None)
                                    if p:
                                        p_paths.append(str(p))
                    except Exception:
                        pass
                    try:
                        dl = alert.getDocumentLayout() if hasattr(alert, "getDocumentLayout") else None
                        if dl is not None:
                            sf = dl.getSelectedFiles() if hasattr(dl, "getSelectedFiles") else get_private_field(dl, "selectedFiles")
                            if sf is not None:
                                it = sf.keySet().iterator()
                                while it.hasNext():
                                    k = it.next()
                                    if k:
                                        d_paths.append(str(k))
                    except Exception:
                        pass
                    try:
                        run_on_ui_thread(lambda: alert.dismiss(True) if hasattr(alert, "dismiss") else None)
                    except Exception:
                        try:
                            alert.dismiss()
                        except Exception:
                            pass
                    if p_paths or d_paths:
                        on_files(p_paths, d_paths)
                def getRevealView(self_d):
                    return None
                def didSelectBot(self_d, user):
                    pass
                def onCameraOpened(self_d):
                    pass
                def needEnterComment(self_d):
                    return False
                def doOnCancel(self_d):
                    pass
                def didSelectPhotos(self_d, *args):
                    pass
                def onSelectedItemsCountChanged(self_d, *args):
                    pass
            try:
                if hasattr(alert, "setAllowEnterCaption"):
                    alert.setAllowEnterCaption(True)
            except Exception:
                pass
            try:
                DocDel = find_class("org.telegram.ui.Components.ChatAttachAlertDocumentLayout$DocumentSelectActivityDelegate")
                if DocDel is not None and hasattr(alert, "setDocumentsDelegate"):
                    class _DocSelDel(dynamic_proxy(DocDel)):
                        def didSelectFiles(self_ds, files_list, caption, notify, scheduleDate, *extra):
                            is_dismissing[0] = True
                            paths = []
                            try:
                                if files_list is not None:
                                    for i in range(int(files_list.size())):
                                        paths.append(str(files_list.get(i)))
                            except Exception:
                                pass
                            try:
                                run_on_ui_thread(lambda: alert.dismiss(True) if hasattr(alert, "dismiss") else None)
                            except Exception:
                                pass
                            if paths:
                                on_files([], paths)
                        def didSelectPhotos(self_ds, *a):
                            pass
                        def startDocumentSelectActivity(self_ds):
                            pass
                    alert.setDocumentsDelegate(_DocSelDel())
            except Exception:
                pass
            alert.setDelegate(_PickDel())
            try:
                alert.init()
            except Exception:
                pass
            if not documents_only:
                try:
                    PhotoLayoutCls = find_class("org.telegram.ui.Components.ChatAttachAlertPhotoLayout")
                    if PhotoLayoutCls is not None and not getattr(self, "_photo_hide_cam_hooked", False):
                        plugin_ref = self
                        class _KeepPickerCameraHook(MethodHook):
                            def before_hooked_method(self_h, param):
                                try:
                                    obj = param.thisObject
                                    if obj is None:
                                        return
                                    alive = []
                                    for a_ref, p_ref, dis_flag in list(plugin_ref._active_picker_photo_entries):
                                        if not dis_flag[0] and hasattr(a_ref, "isShowing") and a_ref.isShowing():
                                            alive.append((a_ref, p_ref, dis_flag))
                                            matched = False
                                            try:
                                                matched = p_ref is not None and p_ref.equals(obj)
                                            except Exception:
                                                pass
                                            if not matched:
                                                try:
                                                    cur_pl = a_ref.getPhotoLayout()
                                                    matched = cur_pl is not None and cur_pl.equals(obj)
                                                except Exception:
                                                    pass
                                            if matched:
                                                param.setResult(None)
                                    plugin_ref._active_picker_photo_entries = alive
                                except Exception:
                                    pass
                        class _KeepCameraCheckHook(MethodHook):
                            def after_hooked_method(self_h, param):
                                try:
                                    obj = param.thisObject
                                    if obj is None:
                                        return
                                    for a_ref, p_ref, dis_flag in list(plugin_ref._active_picker_photo_entries):
                                        if dis_flag[0] or not (hasattr(a_ref, "isShowing") and a_ref.isShowing()):
                                            continue
                                        matched = False
                                        try:
                                            matched = p_ref is not None and p_ref.equals(obj)
                                        except Exception:
                                            pass
                                        if not matched:
                                            try:
                                                cur_pl = a_ref.getPhotoLayout()
                                                matched = cur_pl is not None and cur_pl.equals(obj)
                                            except Exception:
                                                pass
                                        if not matched:
                                            continue
                                        for fld, val in (("deviceHasGoodCamera", True), ("noCameraPermissions", False)):
                                            try:
                                                set_private_field(obj, fld, val)
                                            except Exception:
                                                pass
                                        try:
                                            ad_now = get_private_field(obj, "adapter")
                                            if ad_now is not None and hasattr(ad_now, "notifyDataSetChanged"):
                                                ad_now.notifyDataSetChanged()
                                        except Exception:
                                            pass
                                        break
                                except Exception:
                                    pass
                        hooked_any = False
                        for m in PhotoLayoutCls.getDeclaredMethods():
                            if str(m.getName()) == "hideCamera":
                                try:
                                    m.setAccessible(True)
                                    self.hook_method(m, _KeepPickerCameraHook())
                                    hooked_any = True
                                except Exception:
                                    pass
                            elif str(m.getName()) == "checkCamera":
                                try:
                                    m.setAccessible(True)
                                    self.hook_method(m, _KeepCameraCheckHook())
                                    hooked_any = True
                                except Exception:
                                    pass
                        if hooked_any:
                            self._photo_hide_cam_hooked = True
                            if not hasattr(self, "_active_picker_photo_entries"):
                                self._active_picker_photo_entries = []
                except Exception:
                    pass
                try:
                    pl_init = alert.getPhotoLayout()
                    if pl_init is not None:
                        if not hasattr(self, "_active_picker_photo_entries"):
                            self._active_picker_photo_entries = []
                        self._active_picker_photo_entries.append((alert, pl_init, is_dismissing))
                except Exception:
                    pass
            alert.show()
            if not documents_only:
                def _ensure_camera_visible():
                    try:
                        if is_dismissing[0] or (hasattr(alert, "isShowing") and not alert.isShowing()):
                            return
                        pl = alert.getPhotoLayout()
                        if pl is None:
                            return
                        try:
                            if not hasattr(self, "_active_picker_photo_entries"):
                                self._active_picker_photo_entries = []
                            if not any(e[1] is not None and e[1].equals(pl) for e in list(self._active_picker_photo_entries)):
                                self._active_picker_photo_entries.append((alert, pl, is_dismissing))
                        except Exception:
                            pass
                        try:
                            MC_cls = find_class("org.telegram.messenger.MediaController")
                            cur_all = getattr(MC_cls, "allMediaAlbumEntry", None) if MC_cls is not None else None
                            if cur_all is not None:
                                cur_sel = get_private_field(pl, "selectedAlbumEntry")
                                need_force = cur_sel is None
                                if cur_sel is not None and cur_all is not None:
                                    try:
                                        need_force = not cur_all.equals(cur_sel)
                                    except Exception:
                                        need_force = cur_sel is not cur_all
                                if need_force:
                                    set_private_field(pl, "selectedAlbumEntry", cur_all)
                                    ad = get_private_field(pl, "adapter")
                                    if ad is not None and hasattr(ad, "notifyDataSetChanged"):
                                        ad.notifyDataSetChanged()
                        except Exception:
                            pass
                        try:
                            cc_cached = getattr(self, "_cached_cam_ctrl_cls", None)
                            if cc_cached is None:
                                cc_cached = find_class("org.telegram.messenger.camera.CameraController")
                                if cc_cached is None:
                                    cc_cached = False
                                self._cached_cam_ctrl_cls = cc_cached
                            if cc_cached:
                                cc_cached.getInstance().initCamera(None)
                        except Exception:
                            pass
                        if hasattr(pl, "checkCamera"):
                            try:
                                pl.checkCamera(False)
                            except Exception:
                                pass
                        try:
                            ad_now = get_private_field(pl, "adapter")
                            if ad_now is not None and hasattr(ad_now, "notifyDataSetChanged"):
                                ad_now.notifyDataSetChanged()
                        except Exception:
                            pass
                    except Exception:
                        pass
                try:
                    pl = alert.getPhotoLayout()
                    if pl is not None and hasattr(pl, "checkCamera"):
                        pl.checkCamera(False)
                except Exception:
                    pass
                run_on_ui_thread(_ensure_camera_visible, 100)
                run_on_ui_thread(_ensure_camera_visible, 300)
                run_on_ui_thread(_ensure_camera_visible, 650)
                run_on_ui_thread(_ensure_camera_visible, 1200)
                run_on_ui_thread(_ensure_camera_visible, 2000)
                run_on_ui_thread(_ensure_camera_visible, 3200)
                run_on_ui_thread(_ensure_camera_visible, 5000)
            if documents_only:
                def _switch_to_docs():
                    try:
                        dl = alert.getDocumentLayout() if hasattr(alert, "getDocumentLayout") else get_private_field(alert, "documentLayout")
                        if dl is not None and hasattr(alert, "showLayout"):
                            alert.showLayout(dl)
                        elif hasattr(alert, "openDocumentsLayout"):
                            alert.openDocumentsLayout()
                        else:
                            brv = get_private_field(alert, "buttonsRecyclerView")
                            if brv is not None and brv.getChildCount() > 1:
                                brv.getChildAt(1).performClick()
                    except Exception:
                        pass
                    try:
                        for b_fld in ("buttonsRecyclerView", "buttonsLayout"):
                            bv = get_private_field(alert, b_fld)
                            if bv is not None:
                                bv.setVisibility(View.GONE)
                    except Exception:
                        pass
                run_on_ui_thread(_switch_to_docs, 80)
            if on_text_file is not None:
                def _inject_native_text_tab():
                    try:
                        brv = None
                        try:
                            brv = get_private_field(alert, "buttonsRecyclerView")
                        except Exception:
                            pass
                        if brv is None:
                            return
                        ad = brv.getAdapter()
                        if ad is None:
                            return
                        if not hasattr(self, "_active_text_attach_entries"):
                            self._active_text_attach_entries = []
                        alive = []
                        for e in list(self._active_text_attach_entries):
                            try:
                                if not e[2][0] and hasattr(e[0], "isShowing") and e[0].isShowing():
                                    alive.append(e)
                            except Exception:
                                pass
                        alive.append((alert, on_text_file, is_dismissing, ad, brv, [None]))
                        self._active_text_attach_entries = alive

                        def _find_entry_for_adapter(adapter_obj):
                            for e in list(getattr(self, "_active_text_attach_entries", [])):
                                try:
                                    if e[3] is not None and e[3].equals(adapter_obj):
                                        return e
                                except Exception:
                                    if e[3] is adapter_obj:
                                        return e
                            return None

                        if not getattr(self, "_attach_text_tab_hooked", False):
                            plugin_ref = self
                            ad_cls = ad.getClass()
                            class _AttachCountHook(MethodHook):
                                def after_hooked_method(self_h, param):
                                    try:
                                        ent = _find_entry_for_adapter(param.thisObject)
                                        if ent is not None:
                                            res = int(param.getResult() or 0)
                                            param.setResult(jint(res + 1))
                                    except Exception:
                                        pass

                            def _find_tv_iv_recursive(root_v):
                                found_tv = None
                                found_iv = None
                                if root_v is None:
                                    return None, None
                                stack = [root_v]
                                while stack:
                                    cur = stack.pop(0)
                                    if cur is None:
                                        continue
                                    cname = ""
                                    try:
                                        cname = str(cur.getClass().getName())
                                    except Exception:
                                        pass
                                    if found_tv is None and (isinstance(cur, TextView) or "TextView" in cname):
                                        found_tv = cur
                                    elif found_iv is None and (isinstance(cur, ImageView) or "ImageView" in cname):
                                        found_iv = cur
                                    if found_tv is not None and found_iv is not None:
                                        break
                                    try:
                                        if hasattr(cur, "getChildCount"):
                                            for ci in range(int(cur.getChildCount())):
                                                stack.append(cur.getChildAt(ci))
                                    except Exception:
                                        pass
                                return found_tv, found_iv

                            class _AttachBindHook(MethodHook):
                                def before_hooked_method(self_h, param):
                                    try:
                                        ent = _find_entry_for_adapter(param.thisObject)
                                        if ent is None:
                                            return
                                        holder = param.args[0]
                                        pos = int(param.args[1])
                                        cur_count = int(param.thisObject.getItemCount())
                                        if pos != cur_count - 1:
                                            return
                                        param.setResult(None)
                                        btn = holder.itemView
                                        if btn is None:
                                            return
                                        a_ref, cb_fn, dis_ref, _, _, btn_ref_box = ent
                                        btn_ref_box[0] = btn
                                        try:
                                            btn.setVisibility(View.VISIBLE)
                                            btn.setAlpha(1.0)
                                            btn.setClickable(True)
                                            btn.setFocusable(True)
                                        except Exception:
                                            pass
                                        tab_color = None
                                        try:
                                            sib_brv = get_private_field(a_ref, "buttonsRecyclerView")
                                            if sib_brv is not None and sib_brv.getChildCount() > 1:
                                                sib_tv, _ = _find_tv_iv_recursive(sib_brv.getChildAt(1))
                                                if sib_tv is not None:
                                                    tab_color = sib_tv.getCurrentTextColor()
                                        except Exception:
                                            pass
                                        if tab_color is None:
                                            try:
                                                tab_color = Theme.getColor(Theme.key_dialogTextGray3)
                                            except Exception:
                                                tab_color = Color.parseColor("#A0A4AB")

                                        tv, iv = _find_tv_iv_recursive(btn)
                                        if tv is None:
                                            try:
                                                tv = get_private_field(btn, "textView")
                                            except Exception:
                                                pass
                                        if iv is None:
                                            try:
                                                iv = get_private_field(btn, "imageView")
                                            except Exception:
                                                pass

                                        if tv is not None and iv is not None:
                                            try:
                                                tv.setVisibility(View.VISIBLE)
                                                tv.setAlpha(1.0)
                                                tv.setText(str(plugin_ref._t('text_btn')))
                                                tv.setTextColor(tab_color)
                                            except Exception:
                                                pass
                                            try:
                                                iv.setVisibility(View.VISIBLE)
                                                iv.setAlpha(1.0)
                                                iv.setBackground(None)
                                                iv.setPadding(0, 0, 0, 0)
                                                iv.setImageResource(getattr(R_tg.drawable, 'msg_edit', 0))
                                                iv.setColorFilter(tab_color, PorterDuff.Mode.SRC_IN)
                                                iv.setScaleType(ImageView.ScaleType.CENTER)
                                            except Exception:
                                                pass
                                        else:
                                            try:
                                                ctx_b = btn.getContext()
                                                dp_f = AndroidUtilities.dp
                                                if hasattr(btn, "removeAllViews"):
                                                    btn.removeAllViews()
                                                col = LinearLayout(ctx_b)
                                                col.setOrientation(LinearLayout.VERTICAL)
                                                col.setGravity(Gravity.CENTER)
                                                col.setPadding(dp_f(8), dp_f(6), dp_f(8), dp_f(6))
                                                n_iv = ImageView(ctx_b)
                                                n_iv.setImageResource(getattr(R_tg.drawable, 'msg_edit', 0))
                                                n_iv.setColorFilter(tab_color, PorterDuff.Mode.SRC_IN)
                                                n_iv.setScaleType(ImageView.ScaleType.FIT_CENTER)
                                                col.addView(n_iv, LayoutHelper.createLinear(26, 26, Gravity.CENTER_HORIZONTAL, 0, 0, 0, 3))
                                                n_tv = TextView(ctx_b)
                                                n_tv.setText(str(plugin_ref._t('text_btn')))
                                                n_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11)
                                                n_tv.setTextColor(tab_color)
                                                n_tv.setSingleLine(True)
                                                n_tv.setGravity(Gravity.CENTER)
                                                try:
                                                    n_tv.setTypeface(AndroidUtilities.getTypeface("fonts/rmedium.ttf"))
                                                except Exception:
                                                    pass
                                                col.addView(n_tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_HORIZONTAL))
                                                if hasattr(btn, "addView"):
                                                    btn.addView(col, FrameLayout.LayoutParams(-1, -1, Gravity.CENTER))
                                            except Exception:
                                                pass

                                        def _tap_text_tab(v=None, ar=a_ref, cf=cb_fn, dr=dis_ref):
                                            if dr[0]:
                                                return
                                            dr[0] = True
                                            plugin_ref._plugin_log("INFO", "Text tab tapped (click/touch)")
                                            try:
                                                ar.dismiss(True) if hasattr(ar, "dismiss") else ar.dismiss()
                                            except Exception:
                                                pass
                                            run_on_ui_thread(lambda: cf(), 120)
                                        btn.setOnClickListener(OnClickListener(_tap_text_tab))
                                        try:
                                            class _TextTabTouchTrigger(dynamic_proxy(View.OnTouchListener)):
                                                def __init__(self_t):
                                                    super().__init__()
                                                    self_t._dx = 0.0
                                                    self_t._dy = 0.0
                                                def onTouch(self_t, tv_v, ev):
                                                    try:
                                                        am = ev.getActionMasked()
                                                        if am == MotionEvent.ACTION_DOWN:
                                                            self_t._dx = float(ev.getRawX())
                                                            self_t._dy = float(ev.getRawY())
                                                        elif am == MotionEvent.ACTION_UP:
                                                            slop = float(AndroidUtilities.dp(14))
                                                            if abs(float(ev.getRawX()) - self_t._dx) < slop and abs(float(ev.getRawY()) - self_t._dy) < slop:
                                                                _tap_text_tab(tv_v)
                                                                return True
                                                    except Exception:
                                                        pass
                                                    return False
                                            btn.setOnTouchListener(_TextTabTouchTrigger())
                                        except Exception:
                                            pass
                                    except Exception:
                                        pass

                            class _AttachViewTypeHook(MethodHook):
                                def before_hooked_method(self_h, param):
                                    try:
                                        ent = _find_entry_for_adapter(param.thisObject)
                                        if ent is None:
                                            return
                                        pos = int(param.args[0])
                                        cur_count = int(param.thisObject.getItemCount())
                                        if pos == cur_count - 1:
                                            param.setResult(jint(0))
                                    except Exception:
                                        pass

                            hooked_any = False
                            for m in ad_cls.getDeclaredMethods():
                                mname = str(m.getName())
                                pcount = len(m.getParameterTypes())
                                if mname == "getItemCount" and pcount == 0:
                                    plugin_ref.hook_method(m, _AttachCountHook())
                                    hooked_any = True
                                elif mname == "onBindViewHolder" and pcount == 2:
                                    plugin_ref.hook_method(m, _AttachBindHook())
                                    hooked_any = True
                                elif mname == "getItemViewType" and pcount == 1:
                                    plugin_ref.hook_method(m, _AttachViewTypeHook())
                            if hooked_any:
                                self._attach_text_tab_hooked = True
                        def _trigger_if_text_tab(pos_val):
                            try:
                                cur_ent = _find_entry_for_adapter(ad)
                                if cur_ent is None:
                                    return False
                                a_r, cf_r, dr_r, _, _, _ = cur_ent
                                cnt_now = int(ad.getItemCount())
                                self._plugin_log("INFO", f"buttonsRecyclerView click pos={pos_val}, count={cnt_now}")
                                if int(pos_val) == cnt_now - 1:
                                    if dr_r[0]:
                                        return True
                                    dr_r[0] = True
                                    try:
                                        a_r.dismiss(True) if hasattr(a_r, "dismiss") else a_r.dismiss()
                                    except Exception:
                                        pass
                                    run_on_ui_thread(lambda: cf_r(), 120)
                                    return True
                            except Exception as te_c:
                                self._plugin_log("WARN", f"text tab trigger error: {te_c}")
                            return False
                        try:
                            ItemClickIface = find_class("org.telegram.ui.Components.RecyclerListView$OnItemClickListener")
                            orig_listener = None
                            try:
                                orig_listener = get_private_field(brv, "onItemClickListener")
                            except Exception:
                                pass
                            if ItemClickIface is not None and orig_listener is not None and hasattr(brv, "setOnItemClickListener"):
                                class _TextTabItemClickWrap(dynamic_proxy(ItemClickIface)):
                                    def onItemClick(self_l, view, position):
                                        if _trigger_if_text_tab(position):
                                            return
                                        try:
                                            orig_listener.onItemClick(view, position)
                                        except Exception:
                                            pass
                                brv.setOnItemClickListener(_TextTabItemClickWrap())
                                self._plugin_log("INFO", "Wrapped buttonsRecyclerView OnItemClickListener")
                        except Exception as lce:
                            self._plugin_log("WARN", f"text tab click listener wrap error: {lce}")
                        try:
                            ItemClickExtIface = find_class("org.telegram.ui.Components.RecyclerListView$OnItemClickListenerExtended")
                            orig_ext = None
                            try:
                                orig_ext = get_private_field(brv, "onItemClickListenerExtended")
                            except Exception:
                                pass
                            if ItemClickExtIface is not None and orig_ext is not None and hasattr(brv, "setOnItemClickListener"):
                                class _TextTabItemClickExtWrap(dynamic_proxy(ItemClickExtIface)):
                                    def hasDoubleTap(self_l, view, position):
                                        try:
                                            return bool(orig_ext.hasDoubleTap(view, position))
                                        except Exception:
                                            return False
                                    def onDoubleTap(self_l, view, position, x, y):
                                        try:
                                            orig_ext.onDoubleTap(view, position, x, y)
                                        except Exception:
                                            pass
                                    def onItemClick(self_l, view, position, x, y):
                                        if _trigger_if_text_tab(position):
                                            return
                                        try:
                                            orig_ext.onItemClick(view, position, x, y)
                                        except Exception:
                                            pass
                                brv.setOnItemClickListener(_TextTabItemClickExtWrap())
                                self._plugin_log("INFO", "Wrapped buttonsRecyclerView OnItemClickListenerExtended")
                        except Exception as lcee:
                            self._plugin_log("WARN", f"text tab ext click listener wrap error: {lcee}")
                        try:
                            container_dt = None
                            try:
                                if hasattr(alert, "getContainerView"):
                                    container_dt = alert.getContainerView()
                            except Exception:
                                pass
                            if container_dt is None:
                                try:
                                    container_dt = get_private_field(alert, "containerView")
                                except Exception:
                                    pass
                            if not hasattr(self, "_active_text_attach_state"):
                                self._active_text_attach_state = {}
                            plugin_ref_dt = self

                            def _is_point_in_view_padded(target_v, rx, ry):
                                if target_v is None:
                                    return False
                                try:
                                    loc = jarray('i')([0, 0])
                                    target_v.getLocationOnScreen(loc)
                                    pad = float(AndroidUtilities.dp(6))
                                    x0 = float(int(loc[0])) - pad
                                    y0 = float(int(loc[1])) - pad
                                    w = float(int(target_v.getWidth())) + pad * 2.0
                                    h = float(int(target_v.getHeight())) + pad * 2.0
                                    if w <= pad * 2.0 or h <= pad * 2.0:
                                        return False
                                    return (x0 <= rx <= x0 + w) and (y0 <= ry <= y0 + h)
                                except Exception:
                                    try:
                                        RectCls = find_class("android.graphics.Rect")
                                        rc = RectCls()
                                        if target_v.getGlobalVisibleRect(rc):
                                            return rc.contains(int(rx), int(ry))
                                    except Exception:
                                        pass
                                    return False

                            class _RootTextTabHook(MethodHook):
                                def before_hooked_method(self_dt, param):
                                    try:
                                        entries = [e for e in list(getattr(plugin_ref_dt, "_active_text_attach_entries", [])) if not e[2][0]]
                                        if not entries:
                                            return
                                        ev = param.args[0]
                                        if ev is None:
                                            return
                                        am = int(ev.getActionMasked())
                                        rx = float(ev.getRawX())
                                        ry = float(ev.getRawY())
                                        if am == MotionEvent.ACTION_DOWN:
                                            plugin_ref_dt._active_text_attach_state["down"] = (rx, ry)
                                        elif am == MotionEvent.ACTION_UP:
                                            st = plugin_ref_dt._active_text_attach_state.pop("down", None)
                                            if st is None:
                                                return
                                            slop = float(AndroidUtilities.dp(20))
                                            if abs(rx - st[0]) > slop or abs(ry - st[1]) > slop:
                                                return
                                            for ent in entries:
                                                a_r, cf_r, dr_r, _, bv, btn_box = ent
                                                try:
                                                    if not (hasattr(a_r, "isShowing") and a_r.isShowing()):
                                                        continue
                                                except Exception:
                                                    continue
                                                cand_v = btn_box[0]
                                                if cand_v is None and bv is not None and bv.getChildCount() > 0:
                                                    cand_v = bv.getChildAt(bv.getChildCount() - 1)
                                                if cand_v is None:
                                                    continue
                                                try:
                                                    if int(cand_v.getVisibility()) != int(View.VISIBLE):
                                                        continue
                                                    if float(cand_v.getAlpha()) < 0.25:
                                                        continue
                                                    if hasattr(cand_v, "isShown") and not bool(cand_v.isShown()):
                                                        continue
                                                    _pv = cand_v.getParent()
                                                    _hidden_anc = False
                                                    for _ in range(6):
                                                        if _pv is None:
                                                            break
                                                        if hasattr(_pv, "getVisibility") and int(_pv.getVisibility()) != int(View.VISIBLE):
                                                            _hidden_anc = True
                                                            break
                                                        if hasattr(_pv, "getAlpha") and float(_pv.getAlpha()) < 0.25:
                                                            _hidden_anc = True
                                                            break
                                                        _pv = _pv.getParent() if hasattr(_pv, "getParent") else None
                                                    if _hidden_anc:
                                                        continue
                                                except Exception:
                                                    pass
                                                try:
                                                    _has_sel = False
                                                    for _fn in ("selectedPhotos", "selectedFiles"):
                                                        _sv = get_private_field(a_r, _fn)
                                                        if _sv is not None and hasattr(_sv, "size") and int(_sv.size()) > 0:
                                                            _has_sel = True
                                                            break
                                                    if not _has_sel:
                                                        _pa = get_private_field(a_r, "photoAttachLayout")
                                                        if _pa is not None and hasattr(_pa, "getSelectedItemsCount") and int(_pa.getSelectedItemsCount()) > 0:
                                                            _has_sel = True
                                                    if _has_sel:
                                                        continue
                                                except Exception:
                                                    pass
                                                if _is_point_in_view_padded(cand_v, rx, ry):
                                                    if dr_r[0]:
                                                        param.setResult(True)
                                                        return
                                                    dr_r[0] = True
                                                    plugin_ref_dt._plugin_log("INFO", f"Text tab HIT at ({int(rx)},{int(ry)})")
                                                    param.setResult(True)
                                                    try:
                                                        a_r.dismiss(True) if hasattr(a_r, "dismiss") else a_r.dismiss()
                                                    except Exception as de:
                                                        plugin_ref_dt._plugin_log("WARN", f"alert dismiss error: {de}")
                                                    def _run_open(cb=cf_r):
                                                        try:
                                                            cb()
                                                        except Exception as cbe:
                                                            plugin_ref_dt._plugin_log("ERROR", f"on_text_file error: {cbe}")
                                                    run_on_ui_thread(_run_open, 140)
                                                    return
                                    except Exception as hte:
                                        plugin_ref_dt._plugin_log("WARN", f"root touch hook error: {hte}")
                            if not getattr(self, "_dialog_dispatch_text_hooked", False):
                                hook_targets = []
                                if brv is not None:
                                    hook_targets.append(brv.getClass())
                                    pv = brv.getParent()
                                    if pv is not None:
                                        hook_targets.append(pv.getClass())
                                if container_dt is not None:
                                    hook_targets.append(container_dt.getClass())
                                try:
                                    JavaClassCls = find_class("java.lang.Class")
                                    if JavaClassCls is not None:
                                        dialog_jcls = JavaClassCls.forName("android.app.Dialog")
                                        if dialog_jcls is not None:
                                            hook_targets.append(dialog_jcls)
                                except Exception:
                                    pass
                                seen_dt = set()
                                for tc in hook_targets:
                                    for m in tc.getDeclaredMethods():
                                        if str(m.getName()) == "dispatchTouchEvent" and len(m.getParameterTypes()) == 1:
                                            sig = f"{tc.getName()}.dispatchTouchEvent"
                                            if sig not in seen_dt:
                                                seen_dt.add(sig)
                                                plugin_ref_dt.hook_method(m, _RootTextTabHook())
                                            break
                                if seen_dt:
                                    self._dialog_dispatch_text_hooked = True
                                    self._plugin_log("INFO", f"Text tab root dispatch hooks: {sorted(seen_dt)}")
                        except Exception as dte:
                            self._plugin_log("WARN", f"dispatchTouchEvent hook error: {dte}")
                        try:
                            ad.notifyDataSetChanged()
                        except Exception:
                            pass
                    except Exception as te:
                        self._plugin_log("WARN", f"native text tab hook error: {te}")
                run_on_ui_thread(_inject_native_text_tab, 120)
            return True
        except Exception as e:
            self._plugin_log("WARN", f"_open_file_picker_attach_alert error: {e}")
            return False
