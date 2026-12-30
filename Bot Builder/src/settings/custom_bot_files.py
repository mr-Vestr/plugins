from ..core.deps import *

class _Bot_Settings_custom_bot_files_16Mixin:
    def create_custom_bot_files_submenu(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        sandbox_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        files_dir = bot.get("files_dir") or os.path.join(sandbox_dir, "files")
        os.makedirs(sandbox_dir, exist_ok=True)
        os.makedirs(files_dir, exist_ok=True)

        def _fmt_file_meta(fp):
            parts = []
            try:
                sz = os.path.getsize(fp)
                parts.append(f"{sz / 1024:.1f} KB" if sz >= 1024 else f"{sz} B")
            except Exception:
                pass
            try:
                mt = os.path.getmtime(fp)
                parts.append(datetime.fromtimestamp(mt).strftime("%d.%m.%Y %H:%M"))
            except Exception:
                pass
            return " • ".join(parts)

        root_files = []
        seen = set()
        for folder in (files_dir, sandbox_dir):
            if not os.path.isdir(folder):
                continue
            for fn in sorted(os.listdir(folder)):
                fp = os.path.join(folder, fn)
                if not os.path.isfile(fp) or fn == "bot.py":
                    continue
                if fp in seen:
                    continue
                seen.add(fp)
                root_files.append((fn, fp))

        subfolders = []
        try:
            for dn in sorted(os.listdir(files_dir)):
                dp_sub = os.path.join(files_dir, dn)
                if os.path.isdir(dp_sub):
                    subfolders.append((dn, dp_sub))
        except Exception:
            pass

        def _add_to_dir(target_dir):
            def _on_picked(p_paths, d_paths):
                import shutil
                all_p = list(p_paths or []) + list(d_paths or [])
                added_names = []
                for src_p in all_p:
                    try:
                        if os.path.isfile(src_p):
                            bn = os.path.basename(src_p)
                            shutil.copy2(src_p, os.path.join(target_dir, bn))
                            added_names.append(bn)
                    except Exception:
                        pass
                if added_names:
                    msg_b = self._t('file_added_one', name=added_names[0]) if len(added_names) == 1 else self._t('files_added_many', names=", ".join(added_names[:3]))
                    run_on_ui_thread(lambda m=msg_b: BulletinHelper.show_success(m))
                    self._reload_ui()
            self._open_file_picker_attach_alert(_on_picked, on_text_file=lambda td=target_dir: self._show_text_file_editor_sheet(td))

        def _rel_sandbox_path(target_p):
            try:
                return os.path.relpath(target_p, sandbox_dir).replace("\\", "/")
            except Exception:
                return os.path.basename(target_p)

        items = []
        if not root_files and not subfolders:
            frag = get_last_fragment()
            ctx = frag.getParentActivity() if frag else None
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_files_yet'),
                    self._t('add_photo_or_file'), lambda: _add_to_dir(files_dir),
                    self._t('create_folder'), lambda: self._prompt_create_sandbox_folder_sheet(files_dir)
                )))
            return items
        items.append(Text(
            text=self._t('create_folder'),
            icon='msg_folders',
            accent=True,
            on_click=lambda c: self._prompt_create_sandbox_folder_sheet(files_dir)
        ))
        items.append(Text(
            text=self._t('add_photo_or_file'),
            icon='msg_add',
            accent=True,
            on_click=lambda c: _add_to_dir(files_dir)
        ))
        items.append(Divider())
        def _prompt_rename_folder(folder_name, folder_path):
            frag_r = get_last_fragment()
            act_r = frag_r.getParentActivity() if frag_r else None
            if not act_r:
                return
            dp_r = AndroidUtilities.dp
            sh_r, out_r, _ = self._picker_sheet_container(
                act_r, frag_r, self._t('rename_folder_title'), self._t('rename_folder_sub')
            )
            ibox = LinearLayout(act_r)
            ibox.setOrientation(LinearLayout.VERTICAL)
            ibox.setPadding(dp_r(16), dp_r(12), dp_r(16), dp_r(12))
            try:
                ibg = GradientDrawable()
                ibg.setShape(GradientDrawable.RECTANGLE)
                ibg.setCornerRadius(dp_r(20))
                ibg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
                ibg.setStroke(dp_r(2), Theme.getColor(Theme.key_featuredStickers_addButton))
                ibox.setBackground(ibg)
            except Exception:
                pass
            ed = EditTextBoldCursor(act_r)
            ed.setText(str(folder_name))
            ed.setSingleLine(True)
            ed.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
            try:
                ed.setBackgroundDrawable(None)
                ed.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            except Exception:
                pass
            ibox.addView(ed, LayoutHelper.createLinear(-1, -2))
            out_r.addView(ibox, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 12))
            def _do_rename(v=None):
                new_n = str(ed.getText() or "").strip().replace("/", "").replace("\\", "")
                if not new_n or new_n == folder_name:
                    sh_r.dismiss()
                    return
                dst = os.path.join(os.path.dirname(folder_path), new_n)
                if os.path.exists(dst):
                    BulletinHelper.show_error(self._t('import_error') if hasattr(self, '_t') else "Exists")
                    return
                try:
                    os.rename(folder_path, dst)
                    sh_r.dismiss()
                    self._reload_ui()
                except Exception as e_r:
                    BulletinHelper.show_error(str(e_r))
            out_r.addView(
                self._picker_button(act_r, self._t('save'), _do_rename),
                LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
            )
            self._picker_show_animated(sh_r, out_r)

        def _make_folder_header_card(path_text, folder_name=None, folder_path=None):
            frag_h = get_last_fragment()
            ctx_h = frag_h.getParentActivity() if frag_h else None
            if not ctx_h:
                return None
            dp_h = AndroidUtilities.dp
            card = LinearLayout(ctx_h)
            card.setOrientation(LinearLayout.HORIZONTAL)
            card.setGravity(Gravity.CENTER_VERTICAL)
            card.setPadding(dp_h(16), dp_h(10), dp_h(10), dp_h(10))
            try:
                bg_h = GradientDrawable()
                bg_h.setShape(GradientDrawable.RECTANGLE)
                bg_h.setCornerRadius(dp_h(16))
                bg_h.setColor(Theme.getColor(Theme.key_windowBackgroundWhite))
                card.setBackground(bg_h)
            except Exception:
                pass
            ic_f = ImageView(ctx_h)
            try:
                ic_f.setImageResource(getattr(R_tg.drawable, 'msg_folders'))
                ic_f.setColorFilter(Theme.getColor(Theme.key_featuredStickers_addButton))
            except Exception:
                pass
            card.addView(ic_f, LayoutHelper.createLinear(22, 22, Gravity.CENTER_VERTICAL, 0, 0, 10, 0))
            tv_p = TextView(ctx_h)
            tv_p.setText(str(path_text))
            tv_p.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15)
            tv_p.setTypeface(AndroidUtilities.bold())
            tv_p.setSingleLine(True)
            try:
                TextUtilsCls = find_class("android.text.TextUtils$TruncateAt")
                if TextUtilsCls is not None:
                    tv_p.setEllipsize(TextUtilsCls.MIDDLE)
                tv_p.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
            except Exception:
                pass
            card.addView(tv_p, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL, 0, 0, 8, 0))
            if folder_name and folder_path:
                edit_btn = self._make_circle_icon_btn(ctx_h, 'msg_edit', lambda fn_d=folder_name, fp_d=folder_path: _prompt_rename_folder(fn_d, fp_d))
                card.addView(edit_btn, LayoutHelper.createLinear(36, 36, Gravity.CENTER_VERTICAL, 0, 0, 6, 0))
                del_btn = self._make_circle_icon_btn(ctx_h, 'msg_delete', lambda fn_d=folder_name, fp_d=folder_path: self._confirm_delete_sandbox_folder(fn_d, fp_d))
                try:
                    d_bg = GradientDrawable()
                    d_bg.setShape(GradientDrawable.OVAL)
                    red_c = Theme.getColor(Theme.key_text_RedRegular)
                    d_bg.setColor((red_c & 0x00FFFFFF) | 0x22000000)
                    del_btn.setBackground(d_bg)
                    if del_btn.getChildCount() > 0:
                        del_btn.getChildAt(0).setColorFilter(red_c)
                except Exception:
                    pass
                card.addView(del_btn, LayoutHelper.createLinear(36, 36, Gravity.CENTER_VERTICAL))
            wrap = FrameLayout(ctx_h)
            wrap.setPadding(dp_h(12), dp_h(6), dp_h(12), dp_h(2))
            wrap.addView(card, LayoutHelper.createFrame(-1, -2))
            return wrap

        if root_files:
            hdr_root = _make_folder_header_card("/" + _rel_sandbox_path(files_dir).strip("/"))
            if hdr_root is not None:
                items.append(Custom(view=hdr_root))
            else:
                items.append(Header(text="/" + _rel_sandbox_path(files_dir).strip("/")))
            for fn, fp in root_files:
                items.append(Text(
                    text=fn,
                    subtext=_fmt_file_meta(fp),
                    icon='msg_copy_photo' if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")) else 'msg_archive',
                    on_click=lambda anchor_v, n=fn, p=fp, sd=sandbox_dir: self._show_sandbox_file_item_options(n, p, anchor_v, sandbox_dir=sd)
                ))
        for dn, dp_sub in subfolders:
            items.append(Divider())
            hdr_sub = _make_folder_header_card("/" + _rel_sandbox_path(dp_sub).strip("/"), folder_name=dn, folder_path=dp_sub)
            if hdr_sub is not None:
                items.append(Custom(view=hdr_sub))
            else:
                items.append(Header(text="/" + _rel_sandbox_path(dp_sub).strip("/")))
            items.append(Text(
                text=self._t('add_photo_or_file'),
                icon='msg_add',
                accent=True,
                on_click=lambda c, fd=dp_sub: _add_to_dir(fd)
            ))
            try:
                for fn in sorted(os.listdir(dp_sub)):
                    fp = os.path.join(dp_sub, fn)
                    if not os.path.isfile(fp):
                        continue
                    items.append(Text(
                        text=fn,
                        subtext=_fmt_file_meta(fp),
                        icon='msg_copy_photo' if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")) else 'msg_archive',
                        on_click=lambda anchor_v, n=fn, p=fp, sd=sandbox_dir: self._show_sandbox_file_item_options(n, p, anchor_v, sandbox_dir=sd)
                    ))
            except Exception:
                pass
        return items
