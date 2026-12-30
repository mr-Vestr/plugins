from ..core.deps import *

class _Bot_Ui_install_packages_with_sheet_50Mixin:
    def _install_packages_with_sheet(self, pkg_specs, deps_dir, bot_id=None, on_done=None, on_error=None):
        pkgs = [str(p).strip() for p in (pkg_specs or []) if str(p).strip()]
        if not pkgs:
            return
        os.makedirs(deps_dir, exist_ok=True)
        loading_sheet_ref = [None]
        term_tv_ref = [None]
        term_sv_ref = [None]
        prog_bar_ref = [None]
        prog_val_ref = [5]
        is_done_ref = [False]
        pills_wrap_ref = [None]
        cur_row_ref = [None]
        act_ref = [None]
        pill_count_ref = [0]
        shown_pills = set()
        log_lines = [f"$ pip install {' '.join(pkgs)}"]
        dl_counter = [0]

        def _add_pill(pkg_lbl):
            lbl = str(pkg_lbl or "").strip()
            if not lbl:
                return
            norm_lbl = re.sub(r"[-_.]+", "-", lbl.split("==")[0].strip().lower())
            if not norm_lbl or norm_lbl in shown_pills:
                return
            shown_pills.add(norm_lbl)
            def _ui_pill():
                try:
                    pw = pills_wrap_ref[0]
                    act_p = act_ref[0]
                    if pw is None or act_p is None:
                        return
                    dp_p = AndroidUtilities.dp
                    MAX_VISIBLE_PILLS = 5
                    total_now = len(shown_pills)
                    if total_now > MAX_VISIBLE_PILLS:
                        extra = total_now - MAX_VISIBLE_PILLS
                        more_txt = self._t('and_more_pills', count=extra)
                        more_tv = pw.findViewWithTag("more_pills_badge")
                        if more_tv is not None:
                            more_tv.setText(more_txt)
                            return
                        more_row = LinearLayout(act_p)
                        more_row.setOrientation(LinearLayout.HORIZONTAL)
                        more_row.setGravity(Gravity.CENTER)
                        more_badge = TextView(act_p)
                        more_badge.setTag("more_pills_badge")
                        more_badge.setText(more_txt)
                        more_badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                        more_badge.setTypeface(AndroidUtilities.bold())
                        more_badge.setSingleLine(True)
                        more_badge.setMaxLines(1)
                        more_badge.setPadding(dp_p(12), dp_p(4), dp_p(12), dp_p(4))
                        try:
                            b_bg = GradientDrawable()
                            b_bg.setShape(GradientDrawable.RECTANGLE)
                            b_bg.setCornerRadius(dp_p(12))
                            acc_c = Theme.getColor(Theme.key_featuredStickers_addButton)
                            b_bg.setColor((acc_c & 0x00FFFFFF) | 0x26000000)
                            more_badge.setBackground(b_bg)
                            more_badge.setTextColor(acc_c)
                        except Exception:
                            pass
                        more_row.addView(more_badge, LayoutHelper.createLinear(-2, -2, Gravity.CENTER))
                        pw.addView(more_row, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 2, 0, 4))
                        return
                    if pill_count_ref[0] >= MAX_VISIBLE_PILLS:
                        return
                    if pill_count_ref[0] % 3 == 0 or cur_row_ref[0] is None:
                        nr = LinearLayout(act_p)
                        nr.setOrientation(LinearLayout.HORIZONTAL)
                        nr.setGravity(Gravity.CENTER)
                        pw.addView(nr, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 4))
                        cur_row_ref[0] = nr
                    badge = TextView(act_p)
                    badge.setText(lbl)
                    badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                    badge.setTypeface(AndroidUtilities.bold())
                    badge.setSingleLine(True)
                    badge.setMaxLines(1)
                    badge.setPadding(dp_p(10), dp_p(4), dp_p(10), dp_p(4))
                    try:
                        b_bg = GradientDrawable()
                        b_bg.setShape(GradientDrawable.RECTANGLE)
                        b_bg.setCornerRadius(dp_p(12))
                        acc_c = Theme.getColor(Theme.key_featuredStickers_addButton)
                        b_bg.setColor((acc_c & 0x00FFFFFF) | 0x26000000)
                        badge.setBackground(b_bg)
                        badge.setTextColor(acc_c)
                    except Exception:
                        pass
                    cur_row_ref[0].addView(badge, LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 3, 0, 3, 0))
                    pill_count_ref[0] += 1
                except Exception:
                    pass
            run_on_ui_thread(_ui_pill)

        def _append_log(line, pct=None):
            log_lines.append(str(line))
            def _ui():
                try:
                    if term_tv_ref[0] is not None:
                        term_tv_ref[0].setText("\n".join(log_lines[-80:]))
                    if term_sv_ref[0] is not None:
                        term_sv_ref[0].post(lambda: term_sv_ref[0].fullScroll(ScrollView.FOCUS_DOWN))
                    if pct is not None:
                        prog_val_ref[0] = int(max(0, min(100, pct)))
                    if pct is not None and prog_bar_ref[0] is not None:
                        val_i = int(max(0, min(100, pct)))
                        try:
                            prog_bar_ref[0].setProgress(jint(val_i), True)
                        except Exception:
                            prog_bar_ref[0].setProgress(jint(val_i))
                except Exception:
                    pass
            run_on_ui_thread(_ui)

        def _show_sheet():
            try:
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                sh, outer, sub_tv = self._picker_sheet_container(
                    act, frag,
                    self._t('installing_title'),
                    "",
                    ("mr_vestr/10", 10),
                    swipe_dismiss=True
                )
                try:
                    if sub_tv is not None:
                        sub_tv.setVisibility(View.GONE)
                except Exception:
                    pass
                pills_wrap = LinearLayout(act)
                pills_wrap.setOrientation(LinearLayout.VERTICAL)
                pills_wrap.setGravity(Gravity.CENTER)
                pills_wrap_ref[0] = pills_wrap
                act_ref[0] = act
                cur_row_ref[0] = None
                pill_count_ref[0] = 0
                outer.addView(pills_wrap, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 8))
                _prev_pills = list(shown_pills)
                shown_pills.clear()
                for pkg_lbl in pkgs:
                    _add_pill(pkg_lbl)
                for _pp in _prev_pills:
                    _add_pill(_pp)
                term_box = FrameLayout(act)
                try:
                    t_bg = GradientDrawable()
                    t_bg.setShape(GradientDrawable.RECTANGLE)
                    t_bg.setCornerRadius(dp(16))
                    t_bg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                    term_box.setBackground(t_bg)
                except Exception:
                    pass
                term_box.setPadding(dp(14), dp(12), dp(14), dp(12))
                term_sv = ScrollView(act)
                term_sv.setVerticalScrollBarEnabled(True)
                try:
                    term_sv.setVerticalFadingEdgeEnabled(True)
                    term_sv.setFadingEdgeLength(dp(18))
                    term_sv.setScrollbarFadingEnabled(False)
                except Exception:
                    pass
                term_tv = TextView(act)
                term_tv.setText("\n".join(log_lines))
                term_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                term_tv.setTypeface(Typeface.MONOSPACE)
                try:
                    term_tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
                except Exception:
                    pass
                self._attach_keep_scroll_listener(term_sv, True)
                term_sv.addView(term_tv, FrameLayout.LayoutParams(-1, -2))
                term_box.addView(term_sv, FrameLayout.LayoutParams(-1, -1))
                outer.addView(term_box, LayoutHelper.createLinear(-1, 220, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
                ProgressBarCls = find_class("android.widget.ProgressBar")
                R_attr_Cls = find_class("android.R$attr")
                if ProgressBarCls is not None and R_attr_Cls is not None:
                    pb = ProgressBarCls(act, None, jint(R_attr_Cls.progressBarStyleHorizontal))
                    pb.setIndeterminate(False)
                    pb.setMax(jint(100))
                    pb.setProgress(jint(prog_val_ref[0]))
                    try:
                        acc_c = Theme.getColor(Theme.key_featuredStickers_addButton)
                        pb.setProgressTintList(ColorStateList.valueOf(acc_c))
                        pb.setProgressBackgroundTintList(ColorStateList.valueOf((acc_c & 0x00FFFFFF) | 0x33000000))
                    except Exception:
                        pass
                    outer.addView(pb, LayoutHelper.createLinear(-1, 6, PICKER_PAD_H, 8, PICKER_PAD_H, 14))
                    prog_bar_ref[0] = pb
                outer.addView(
                    self._picker_button(act, self._t('close'), lambda v=None: sh.dismiss() if loading_sheet_ref[0] else None),
                    LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, 6, PICKER_BUTTON_PAD_H, 16)
                )
                term_tv_ref[0] = term_tv
                term_sv_ref[0] = term_sv
                loading_sheet_ref[0] = sh
                self._attach_bg_dismiss_listener(sh, is_done_ref, lambda: run_on_ui_thread(_show_sheet))
                self._picker_show_animated(sh, outer)
            except Exception:
                pass
        run_on_ui_thread(_show_sheet)

        def _py_ver_ok(req_py):
            import sys
            if not req_py:
                return True
            cur_v = (sys.version_info.major, sys.version_info.minor, sys.version_info.micro)
            for part in str(req_py).split(","):
                m = re.match(r"\s*(>=|<=|>|<|==|!=)\s*(\d+(?:\.\d+)*)", part)
                if not m:
                    continue
                op, vs = m.group(1), m.group(2)
                vt = tuple(int(x) for x in vs.split("."))
                while len(vt) < 3:
                    vt = vt + (0,)
                if op == ">=" and not (cur_v >= vt): return False
                if op == "<=" and not (cur_v <= vt): return False
                if op == ">" and not (cur_v > vt): return False
                if op == "<" and not (cur_v < vt): return False
                if op == "==" and cur_v[:len(vs.split("."))] != tuple(int(x) for x in vs.split(".")): return False
                if op == "!=" and cur_v[:len(vs.split("."))] == tuple(int(x) for x in vs.split(".")): return False
            return True

        def _install_one(spec_str, visited, is_top_level=False):
            import urllib.request, ssl, io, sys, importlib.machinery as _imp_mach
            pkg_name, pinned_ver = self._parse_pkg_spec(spec_str)
            norm = re.sub(r"[-_.]+", "-", pkg_name.strip().lower())
            if not norm or norm in visited:
                return True, "", ""
            visited.add(norm)
            try:
                ctx_ssl = ssl.create_default_context()
                meta = {}
                whl_url = None
                installed_ver = pinned_ver or ""
                if not norm.startswith("chaquopy-"):
                    if pinned_ver:
                        api_url = f"https://pypi.org/pypi/{pkg_name}/{pinned_ver}/json"
                    else:
                        api_url = f"https://pypi.org/pypi/{pkg_name}/json"
                    try:
                        req = urllib.request.Request(api_url, headers={"User-Agent": "BotBuilder/1.0"})
                        with urllib.request.urlopen(req, timeout=20, context=ctx_ssl) as resp:
                            meta = json.loads(resp.read().decode("utf-8"))
                    except Exception as me:
                        if pinned_ver:
                            return False, f"{pkg_name}=={pinned_ver}: {me}", ""
                        meta = {}
                if meta:
                    installed_ver = str((meta.get("info") or {}).get("version") or installed_ver)
                urls = meta.get("urls") or []
                info_rp = (meta.get("info") or {}).get("requires_python")
                if urls and (pinned_ver or _py_ver_ok(info_rp)):
                    for u in urls:
                        fn = str(u.get("filename") or "")
                        if fn.endswith("-none-any.whl") and (pinned_ver or _py_ver_ok(u.get("requires_python"))):
                            whl_url = u.get("url")
                            break
                if not whl_url and meta and not pinned_ver:
                    releases = meta.get("releases") or {}
                    for rel_ver in reversed(list(releases.keys())):
                        for u in (releases.get(rel_ver) or []):
                            fn = str(u.get("filename") or "")
                            if fn.endswith("-none-any.whl") and _py_ver_ok(u.get("requires_python")):
                                whl_url = u.get("url")
                                installed_ver = str(rel_ver)
                                break
                        if whl_url:
                            break
                if not whl_url:
                    return False, f"{spec_str}: no compatible pure-Python wheel found on PyPI", ""
                if not installed_ver:
                    _vm = re.search(r"-([0-9]+\.[0-9]+(?:\.[0-9a-zA-Z]+)*)-", os.path.basename(whl_url))
                    if _vm:
                        installed_ver = _vm.group(1)
                dl_counter[0] += 1
                base_p = min(90, 8 + (dl_counter[0] - 1) * 9)
                _append_log(f"> Downloading {pkg_name}{(' ' + installed_ver) if installed_ver else ''} ({os.path.basename(whl_url)})...", base_p)
                wreq = urllib.request.Request(whl_url, headers={"User-Agent": "BotBuilder/1.0"})
                with urllib.request.urlopen(wreq, timeout=45, context=ctx_ssl) as wresp:
                    total_len = int(wresp.headers.get("Content-Length") or 0)
                    chunks = []
                    read_so_far = 0
                    last_pct = base_p
                    while True:
                        ch = wresp.read(16384)
                        if not ch:
                            break
                        chunks.append(ch)
                        read_so_far += len(ch)
                        if total_len > 0:
                            cur_pct = min(96, base_p + int((read_so_far / total_len) * 9))
                            if cur_pct > last_pct:
                                last_pct = cur_pct
                                def _upd_pb(pv=cur_pct):
                                    try:
                                        if prog_bar_ref[0] is not None:
                                            prog_bar_ref[0].setProgress(jint(pv))
                                    except Exception:
                                        pass
                                run_on_ui_thread(_upd_pb)
                    wbytes = b"".join(chunks)
                whl_reqs = []
                extracted_files = []
                top_items = set()
                with zipfile.ZipFile(io.BytesIO(wbytes), "r") as zf:
                    for zi in zf.infolist():
                        if zi.filename.endswith(".dist-info/METADATA"):
                            try:
                                m_txt = zf.read(zi.filename).decode("utf-8", errors="replace")
                                for ml in m_txt.splitlines():
                                    if ml.startswith("Requires-Dist:"):
                                        whl_reqs.append(ml.split(":", 1)[1].strip())
                                    elif ml.startswith("Version:") and not installed_ver:
                                        installed_ver = ml.split(":", 1)[1].strip()
                            except Exception:
                                pass
                        if zi.filename.endswith("/") or ".dist-info/" in zi.filename or ".data/" in zi.filename:
                            continue
                        dest = _bb_safe_archive_path(deps_dir, zi.filename)
                        os.makedirs(os.path.dirname(dest), exist_ok=True)
                        with open(dest, "wb") as out_f:
                            out_f.write(zf.read(zi.filename))
                        extracted_files.append(zi.filename)
                        top_items.add(zi.filename.split("/")[0])
                manifest = self._load_deps_manifest(deps_dir)
                canon_name = str((meta.get("info") or {}).get("name") or pkg_name)
                manifest[canon_name] = {
                    "name": canon_name,
                    "version": installed_ver,
                    "top_items": sorted(top_items),
                    "files": extracted_files[:400],
                }
                self._save_deps_manifest(deps_dir, manifest)
                storage_bots_prefix = os.path.join(self._get_storage_root(), "bots")
                non_sandbox_paths = [p for p in sys.path if storage_bots_prefix not in str(p)]
                reqs = whl_reqs or ((meta.get("info") or {}).get("requires_dist") or [])
                for r in reqs:
                    rs = str(r or "")
                    if "extra ==" in rs or "extra==" in rs:
                        continue
                    if ";" in rs:
                        marker = rs.split(";", 1)[1].lower()
                        if "win32" in marker or "darwin" in marker or "windows" in marker or "macos" in marker:
                            if "not in" not in marker and "!=" not in marker:
                                continue
                        if "python_version" in marker and "<" in marker and ("3.8" in marker or "3.9" in marker):
                            continue
                    dep_pkg = re.split(r"[<>=!~;\[\s]", rs.strip())[0].strip()
                    if dep_pkg:
                        dep_mod = dep_pkg.replace("-", "_")
                        already = os.path.isdir(os.path.join(deps_dir, dep_mod)) or os.path.isfile(os.path.join(deps_dir, f"{dep_mod}.py"))
                        if not already:
                            try:
                                if _imp_mach.PathFinder.find_spec(dep_mod, non_sandbox_paths + [deps_dir]) is not None:
                                    already = True
                            except Exception:
                                pass
                        if not already:
                            _add_pill(dep_pkg)
                            _append_log(f"> Dependency: {dep_pkg}...")
                            ok_d, err_d, ver_d = _install_one(dep_pkg, visited, is_top_level=False)
                            if not ok_d:
                                _append_log(f"! Dep skipped: {err_d}")
                            else:
                                _append_log(f"OK dep: {dep_pkg} ({ver_d or 'installed'})")
                return True, "", installed_ver
            except Exception as pe:
                return False, f"{spec_str}: {pe}", ""

        def _worker():
            visited = set()
            last_ver = ""
            ok_all = True
            err_msg = ""
            for p in pkgs:
                _append_log(f"> Installing {p}...")
                ok, err, ver = _install_one(p, visited, is_top_level=True)
                if not ok:
                    ok_all = False
                    err_msg = err
                    _append_log(f"ERROR: {err}", 100)
                    break
                last_ver = ver
                _append_log(f"OK: {p} ({ver or 'latest'})", min(98, 20 + int(75 * (pkgs.index(p) + 1) / max(1, len(pkgs)))))
            def _close_sheet():
                is_done_ref[0] = True
                try:
                    if loading_sheet_ref[0] is not None:
                        loading_sheet_ref[0].dismiss()
                        loading_sheet_ref[0] = None
                except Exception:
                    pass
            if ok_all:
                _append_log("Done!", 100)
                time.sleep(0.35)
                run_on_ui_thread(_close_sheet)
                if on_done:
                    run_on_ui_thread(lambda v=last_ver: on_done(v))
                else:
                    run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('lib_installed_ok')))
            else:
                time.sleep(0.6)
                run_on_ui_thread(_close_sheet)
                if on_error:
                    run_on_ui_thread(lambda e=err_msg: on_error(e))
                else:
                    run_on_ui_thread(lambda e=err_msg: self._show_error_bulletin(self._t('import_error'), e))
        threading.Thread(target=_worker, daemon=True).start()
