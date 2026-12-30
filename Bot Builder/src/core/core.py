from .deps import *

class BotCoreMixin:
    _BG_NOTIFICATION_OPEN_ACTION = "org.botbuilder.action.OPEN_SETTINGS"
    _BG_NOTIFICATION_DISABLE_ACTION = "org.botbuilder.action.DISABLE_BACKGROUND"
    _BG_NOTIFICATION_HANDLED_SUFFIX = ".HANDLED"

    def _apply_native_reorder_hook(self, activity, items, adapter):
        try:
            info = getattr(self, "_pending_reorder_info", None)
            if not info:
                return

            mids = [str(x) for x in (info.get("mids") or [])]
            fids = [str(x) for x in (info.get("fids") or [])]
            msg_titles = list(info.get("msg_titles") or [])
            proc_titles = list(info.get("proc_titles") or [])
            if not mids and not fids:
                if hasattr(self, "_active_reorder_ctx"):
                    self._active_reorder_ctx.clear()
                self._reorder_generation = getattr(self, "_reorder_generation", 0) + 1
                return
            if items is None or adapter is None:
                pass
                return
            try:
                n_total = int(items.size())
                all_items = [items.get(i) for i in range(n_total)]
            except Exception as e:
                pass
                return
            if not all_items:
                return
            def _item_text(item):
                for attr_name in ("text",):
                    try:
                        value = getattr(item, attr_name, None)
                        if value is not None and str(value):
                            return str(value)
                    except Exception:
                        pass
                for attr_name in ("settingItem", "object"):
                    try:
                        value = getattr(item, attr_name, None)
                        if value is not None:
                            row_text = getattr(value, "text", None)
                            if row_text is not None and str(row_text):
                                return str(row_text)
                    except Exception:
                        pass
                return ""

            row_texts = [_item_text(item) for item in all_items]
            n = len(all_items)

            def _find_block(titles, header_text=None, search_backward=False):
                count = len(titles)
                if not count or count > n:
                    return -1
                minimum = 0
                if header_text:
                    for pos, text_value in enumerate(row_texts):
                        if text_value == header_text:
                            minimum = pos + 1
                            break
                starts = range(n - count, minimum - 1, -1) if search_backward else range(minimum, n - count + 1)
                for pos in starts:
                    if row_texts[pos:pos + count] == titles:
                        return pos
                return -1

            msg_header_label = self._t('operations_order') if info.get("fn_id") else self._t('messages_menu')
            msg_start = _find_block(msg_titles, msg_header_label) if mids else -1
            proc_start = _find_block(proc_titles, self._t('processors_menu'), True) if fids else -1

            if mids and msg_start < 0:
                try:
                    header_idx = row_texts.index(msg_header_label)
                    msg_start = header_idx + (1 if info.get("fn_id") else 2)
                    if msg_start + len(mids) > n:
                        msg_start = -1
                except Exception:
                    pass
            if fids and proc_start < 0:
                try:
                    header_idx = row_texts.index(self._t('processors_menu'))
                    proc_start = header_idx + 2
                    if proc_start + len(fids) > n:
                        proc_start = -1
                except Exception:
                    pass

            if (mids and msg_start < 0) or (fids and proc_start < 0):
                pass
                return

            reorder_icon = None
            reorder_id = 0
            try:
                ContextCompatCls = find_class("androidx.core.content.ContextCompat")
                reorder_id = int(getattr(R_tg.drawable, "list_reorder", 0) or 0)
                context = None
                try:
                    context = activity.getContext()
                except Exception:
                    try:
                        context = activity.getParentActivity()
                    except Exception:
                        pass
                if context is None:
                    context = ApplicationLoader.applicationContext
                if reorder_id and context is not None:
                    if ContextCompatCls is not None:
                        reorder_icon = ContextCompatCls.getDrawable(context, jint(reorder_id))
                    else:
                        reorder_icon = context.getResources().getDrawable(jint(reorder_id))
            except Exception as e:
                pass

            if reorder_icon is None:
                pass

            IntegerCls = find_class("java.lang.Integer")
            message_token_to_id = {index: mid for index, mid in enumerate(mids)}
            processor_token_to_id = {index: fid for index, fid in enumerate(fids)}
            info["_message_token_to_id"] = message_token_to_id
            info["_processor_token_to_id"] = processor_token_to_id
            message_section_id = None
            processor_section_id = None
            if info.get("fn_id"):
                msg_header_start = msg_start - 1 if mids and msg_start >= 1 else -1
            else:
                msg_header_start = msg_start - 2 if mids and msg_start >= 2 else -1
            proc_header_start = proc_start - 2 if fids and proc_start >= 2 else -1
            try:
                items.clear()
                pos = 0
                while pos < n:
                    if msg_header_start >= 0 and pos == msg_header_start:
                        adapter.whiteSectionStart()
                        items.add(all_items[pos])
                        pos += 1
                    elif proc_header_start >= 0 and pos == proc_header_start:
                        adapter.whiteSectionStart()
                        items.add(all_items[pos])
                        pos += 1
                    elif msg_start >= 0 and pos == msg_start:
                        message_section_id = int(adapter.reorderSectionStart())
                        for offset, row in enumerate(all_items[msg_start:msg_start + len(mids)]):
                            token = IntegerCls.valueOf(jint(offset)) if IntegerCls is not None else jint(offset)
                            row.object = token
                            if reorder_icon is not None:
                                row.object2 = reorder_icon
                            items.add(row)
                        adapter.reorderSectionEnd()
                        adapter.whiteSectionEnd()
                        pos += len(mids)
                    elif proc_start >= 0 and pos == proc_start:
                        processor_section_id = int(adapter.reorderSectionStart())
                        for offset, row in enumerate(all_items[proc_start:proc_start + len(fids)]):
                            token = IntegerCls.valueOf(jint(offset)) if IntegerCls is not None else jint(offset)
                            row.object = token
                            if reorder_icon is not None:
                                row.object2 = reorder_icon
                            items.add(row)
                        adapter.reorderSectionEnd()
                        adapter.whiteSectionEnd()
                        pos += len(fids)
                    else:
                        items.add(all_items[pos])
                        pos += 1
                info["_message_section_id"] = message_section_id
                info["_processor_section_id"] = processor_section_id
            except Exception as e:
                try:
                    items.clear()
                    for row in all_items:
                        items.add(row)
                except Exception:
                    pass
                pass
                return

            SystemCls = find_class("java.lang.System")
            Cb2 = find_class("org.telegram.messenger.Utilities$Callback2")
            LongClickIface = find_class("org.telegram.ui.Components.RecyclerListView$OnItemLongClickListener")

            def _is_urv(view):
                if view is None:
                    return False
                try:
                    return all(callable(getattr(view, name, None)) for name in (
                        "listenReorder", "allowReorder", "startDrag",
                        "setReorderHandleOnly", "setReorderLongPressEnabled",
                        "setOnItemLongClickListener"
                    ))
                except Exception:
                    return False

            def _find_in_view_tree(view, depth=0):
                if view is None or depth > 12:
                    return None
                if _is_urv(view):
                    return view
                try:
                    child_count = int(view.getChildCount())
                except Exception:
                    return None
                for child_index in range(child_count):
                    try:
                        found = _find_in_view_tree(view.getChildAt(child_index), depth + 1)
                        if found is not None:
                            return found
                    except Exception:
                        pass
                return None

            def _find_urv(obj):
                if obj is None:
                    return None
                try:
                    value = self._get_private_field(obj, "listView")
                    if _is_urv(value):
                        return value
                except Exception:
                    pass
                for field_name in ("listView", "recyclerView", "universalRecyclerView", "fragmentView", "view"):
                    try:
                        value = getattr(obj, field_name, None)
                    except Exception:
                        value = None
                    if not _is_urv(value):
                        try:
                            value = self._get_private_field(obj, field_name) or value
                        except Exception:
                            pass
                    if _is_urv(value):
                        return value
                    found = _find_in_view_tree(value)
                    if found is not None:
                        return found
                try:
                    cls = obj.getClass()
                    while cls is not None:
                        for field in cls.getDeclaredFields():
                            try:
                                field.setAccessible(True)
                                value = field.get(obj)
                                if _is_urv(value):
                                    return value
                                found = _find_in_view_tree(value)
                                if found is not None:
                                    return found
                            except Exception:
                                pass
                        cls = cls.getSuperclass()
                except Exception:
                    pass
                return None
            reorder_generation = getattr(self, "_reorder_generation", 0) + 1
            self._reorder_generation = reorder_generation
            bind_adapter_hash = None
            if SystemCls is not None and adapter is not None:
                try:
                    bind_adapter_hash = int(SystemCls.identityHashCode(adapter))
                except Exception:
                    bind_adapter_hash = None

            def _bind_lv():
                try:
                    if getattr(self, "_reorder_generation", None) != reorder_generation:
                        return
                    target_lv = _find_urv(adapter) or _find_urv(activity)
                    if target_lv is None:
                        pass
                        return
                    if SystemCls is not None:
                        lv_hash = int(SystemCls.identityHashCode(target_lv))
                    else:
                        lv_hash = id(target_lv)

                    try:
                        _current_adapter = target_lv.getAdapter()
                    except Exception:
                        _current_adapter = None
                    if bind_adapter_hash is not None and _current_adapter is not None and SystemCls is not None:
                        try:
                            if int(SystemCls.identityHashCode(_current_adapter)) != bind_adapter_hash:
                                return
                        except Exception:
                            pass

                    if not hasattr(self, "_active_reorder_ctx"):
                        self._active_reorder_ctx = {}
                    if not hasattr(self, "_reorder_views"):
                        self._reorder_views = {}
                    self._reorder_views[lv_hash] = target_lv
                    self._active_reorder_ctx[lv_hash] = {
                        "bot_id": info["bot_id"],
                        "h_type": info["h_type"],
                        "h_id": info["h_id"],
                        "bc_id": info.get("bc_id"),
                        "fn_id": info.get("fn_id"),
                        "step_path": info.get("step_path"),
                        "info": info,
                    }

                    if not hasattr(self, "_reordered_listviews"):
                        self._reordered_listviews = set()
                    if not hasattr(self, "_reorder_callbacks_by_lv"):
                        self._reorder_callbacks_by_lv = {}
                    if Cb2 is None:
                        pass
                        return

                    callback = self._reorder_callbacks_by_lv.get(lv_hash)
                    if callback is None:
                        plugin_ref = self

                        class _NativeReorderCb(dynamic_proxy(Cb2)):
                            def run(self_r, section_id, u_items):
                                try:
                                    active = plugin_ref._active_reorder_ctx.get(lv_hash)
                                    if not active:
                                        return
                                    bot_id = active.get("bot_id")
                                    h_type = active.get("h_type")
                                    h_id = active.get("h_id")
                                    current_info = active.get("info")
                                    if not current_info:
                                        return
                                    section = int(section_id)
                                    new_messages = []
                                    new_processors = []
                                    message_section = current_info.get("_message_section_id")
                                    processor_section = current_info.get("_processor_section_id")
                                    if message_section is not None and section == int(message_section):
                                        token_to_id = current_info.get("_message_token_to_id") or {}
                                        expected_count = len(current_info.get("mids") or [])
                                        for index in range(int(u_items.size())):
                                            row = u_items.get(index)
                                            token_obj = row.object
                                            try:
                                                token = int(token_obj.intValue())
                                            except Exception:
                                                token = int(token_obj)
                                            mapped_id = token_to_id.get(token)
                                            if mapped_id is not None:
                                                new_messages.append(str(mapped_id))
                                        if len(new_messages) != expected_count or len(set(new_messages)) != expected_count:
                                            new_messages = []
                                        elif new_messages == [str(x) for x in (current_info.get("mids") or [])]:
                                            new_messages = []

                                    elif processor_section is not None and section == int(processor_section):
                                        token_to_id = current_info.get("_processor_token_to_id") or {}
                                        expected_count = len(current_info.get("fids") or [])
                                        for index in range(int(u_items.size())):
                                            row = u_items.get(index)
                                            token_obj = row.object
                                            try:
                                                token = int(token_obj.intValue())
                                            except Exception:
                                                token = int(token_obj)
                                            mapped_id = token_to_id.get(token)
                                            if mapped_id is not None:
                                                new_processors.append(str(mapped_id))
                                        if len(new_processors) != expected_count or len(set(new_processors)) != expected_count:
                                            new_processors = []
                                        elif new_processors == [str(x) for x in (current_info.get("fids") or [])]:
                                            new_processors = []
                                    did_save = False
                                    if new_messages:
                                        bc_id = active.get("bc_id")
                                        fn_id_r = active.get("fn_id")
                                        step_path_r = active.get("step_path")
                                        message_saved = [False]
                                        def _save_messages(bot_data):
                                            if fn_id_r:
                                                for fn_item in (bot_data.get("functions") or []):
                                                    if str(fn_item.get("id")) == str(fn_id_r):
                                                        sl = plugin_ref._get_step_list_by_path(fn_item, step_path_r)
                                                        if sl is not None and len(new_messages) == len(sl):
                                                            new_ord = [int(x) for x in new_messages]
                                                            if sorted(new_ord) == list(range(len(sl))):
                                                                sl[:] = [sl[k] for k in new_ord]
                                                                message_saved[0] = True
                                                        break
                                            elif bc_id:
                                                for bc_item in (bot_data.get("broadcasts") or []):
                                                    if str(bc_item.get("id")) == str(bc_id):
                                                        bc_item["message_ids"] = list(new_messages)
                                                        bc_item["message_id"] = new_messages[0] if new_messages else ""
                                                        message_saved[0] = True
                                                        break
                                            else:
                                                for handler_item in (bot_data.get("handlers") or {}).get(h_type, []):
                                                    if str(handler_item.get("id")) == str(h_id):
                                                        handler_item["message_ids"] = list(new_messages)
                                                        handler_item["message_id"] = new_messages[0] if new_messages else ""
                                                        message_saved[0] = True
                                                        break
                                        plugin_ref._update_bot(bot_id, _save_messages)
                                        did_save = bool(message_saved[0]) or did_save
                                        if not message_saved[0]:
                                            pass
                                        else:
                                            if fn_id_r:
                                                old_titles = list(current_info.get("msg_titles") or [])
                                                new_ord = [int(x) for x in new_messages]
                                                current_info["mids"] = [str(i) for i in range(len(new_ord))]
                                                current_info["msg_titles"] = [old_titles[k] for k in new_ord if 0 <= k < len(old_titles)]
                                                pass
                                            else:
                                                updated_bot = plugin_ref._get_bot(bot_id) or {}
                                                message_map = {str(m.get("id")): m for m in (updated_bot.get("messages") or [])}
                                                current_info["mids"] = list(new_messages)
                                                current_info["msg_titles"] = [
                                                    str(message_map.get(mid, {}).get('name') or mid)
                                                    for mid in new_messages
                                                ]
                                                pass

                                    if new_processors:
                                        processors_saved = [False]
                                        def _save_processors(bot_data):
                                            for handler_item in (bot_data.get("handlers") or {}).get(h_type, []):
                                                if str(handler_item.get("id")) == str(h_id):
                                                    handler_item["functions"] = list(new_processors)
                                                    processors_saved[0] = True
                                                    break
                                        plugin_ref._update_bot(bot_id, _save_processors)
                                        did_save = bool(processors_saved[0]) or did_save
                                        if not processors_saved[0]:
                                            pass
                                        else:
                                            updated_bot = plugin_ref._get_bot(bot_id) or {}
                                            function_map = {str(fn.get("id")): fn for fn in (updated_bot.get("functions") or [])}
                                            current_info["fids"] = list(new_processors)
                                            current_info["proc_titles"] = [
                                                str(function_map.get(fid, {}).get('name') or fid)
                                                for fid in new_processors
                                            ]
                                            pass
                                    if did_save and not active.get("fn_id"):
                                        plugin_ref._reload_ui(350)
                                except Exception as callback_error:
                                    pass
                        callback = _NativeReorderCb()
                        self._reorder_callbacks_by_lv[lv_hash] = callback
                        if not hasattr(self, "_urv_cb_refs"):
                            self._urv_cb_refs = []
                        self._urv_cb_refs = self._urv_cb_refs[-30:] + [callback]
                    if lv_hash not in self._reordered_listviews:
                        target_lv.listenReorder(callback)
                        self._reordered_listviews.add(lv_hash)
                    target_lv.setReorderHandleOnly(False)
                    target_lv.setReorderLongPressEnabled(False)
                    target_lv.allowReorder(True)
                    try:
                        active_adapter = target_lv.getAdapter()
                    except Exception:
                        active_adapter = adapter
                    if active_adapter is None:
                        active_adapter = adapter
                    try:
                        active_adapter.listenReorder(callback)
                    except Exception as adapter_callback_error:
                        pass
                    try:
                        active_adapter.updateReorder(True)
                    except Exception as adapter_flag_error:
                        pass
                    try:
                        child_count = int(target_lv.getChildCount())
                        for child_index in range(child_count):
                            child = target_lv.getChildAt(child_index)
                            holder = target_lv.getChildViewHolder(child)
                            active_adapter.updateReorder(holder, True)
                    except Exception:
                        pass
                    if LongClickIface is None:
                        pass
                    else:
                        if not hasattr(self, "_reorder_long_click_proxies"):
                            self._reorder_long_click_proxies = {}
                        long_click_proxy = self._reorder_long_click_proxies.get(lv_hash)
                        if long_click_proxy is None:
                            plugin_ref = self
                            old_long_click = self._get_private_field(target_lv, "onItemLongClickListener")
                            old_long_click_extended = self._get_private_field(target_lv, "onItemLongClickListenerExtended")

                            class _ReorderLongClick(dynamic_proxy(LongClickIface)):
                                def onItemClick(self_r, view, position):
                                    try:
                                        pos = int(position)
                                        active_ctx = plugin_ref._active_reorder_ctx.get(lv_hash) if hasattr(plugin_ref, "_active_reorder_ctx") else None
                                        current_adapter = target_lv.getAdapter()
                                        if active_ctx is not None and current_adapter is not None and current_adapter.isReorderItem(jint(pos)):
                                            holder = target_lv.getChildViewHolder(view)
                                            if holder is None:
                                                holder = target_lv.findViewHolderForAdapterPosition(jint(pos))
                                            if holder is not None:
                                                target_lv.startDrag(holder)
                                                return True
                                    except Exception as drag_error:
                                        pass
                                    try:
                                        if old_long_click is not None:
                                            return bool(old_long_click.onItemClick(view, position))
                                        if old_long_click_extended is not None:
                                            return bool(old_long_click_extended.onItemClick(view, position, 0.0, 0.0))
                                    except Exception as delegate_error:
                                        pass
                                    return False
                            long_click_proxy = _ReorderLongClick()
                            self._reorder_long_click_proxies[lv_hash] = long_click_proxy
                            if not hasattr(self, "_reorder_long_click_refs"):
                                self._reorder_long_click_refs = []
                            self._reorder_long_click_refs = self._reorder_long_click_refs[-30:] + [long_click_proxy]
                        target_lv.setOnItemLongClickListener(long_click_proxy)
                except Exception as bind_error:
                    pass
            _bind_lv()
            run_on_ui_thread(_bind_lv)
            run_on_ui_thread(_bind_lv, 180)
            run_on_ui_thread(_bind_lv, 450)
        except Exception as e:
            pass

    def __init__(self):
        self._base_init()
        self._header_sticker_loaded = False
        self._users_table_mode = False
        self._users_search_query = ''
        self._bots_lock = threading.RLock()
        self._custom_install_lock = threading.RLock()
        self._runners = {}
        self._settings_activity_hooks = []
        self._doc_hook_installed = False
        self._bg_service_start_hook_ref = None
        self._bg_service_timeout_hook_ref = None
        self._bg_notification_intent_hook_ref = None
        self._bg_service_instance = None
        self._bg_service_hook_lock = threading.RLock()
        self._bg_service_promoting = False
        self._bg_service_is_foreground = False
        self._bg_service_confirmed = False
        self._bg_service_announce_enabled = False
        self._current_bot_id = None
        self._current_h_type = None
        self._current_h_id = None

    def on_plugin_load(self):
        self._force_load_stickers()
        self._badge_manager = BadgeManager(self)
        self._setup_deeplink_hook()
        self._setup_settings_header_hook()
        self._setup_settings_activity_hook()
        self._update_main_plugins_menu()
        self._add_document_hook()
        if self._is_exteragram_client():
            try:
                self._install_background_notification_intent_hook()
                self._install_background_service_hooks()
                if self.get_setting('background_work_exteragram', False):
                    try:
                        _host_paused = bool(ApplicationLoader.mainInterfacePaused)
                    except Exception:
                        _host_paused = True
                    if not _host_paused:
                        run_on_ui_thread(lambda: self._ensure_background_service_running(), 1200)
            except Exception as _bg_load_error:
                pass
        threading.Thread(target=self._fetch_and_apply_config, daemon=True).start()
        self._check_for_updates_on_load_with_timeout()
        pass

    def on_app_event(self, event_type):
        try:
            if str(event_type).upper().endswith("RESUME") and self._is_exteragram_client():
                if self.get_setting('background_work_exteragram', False):
                    run_on_ui_thread(lambda: self._ensure_background_service_running(), 500)
        except Exception as _bg_event_error:
            pass

    def on_plugin_unload(self):
        try:
            if self.get_setting('background_work_exteragram', False):
                self._disable_background_work(show_message=False, persist_setting=False)
        except Exception as _bg_unload_error:
            pass
        self._stop_all_bots()
        for _href_attr in ("_bg_notification_intent_hook_ref", "_bg_service_start_hook_ref", "_bg_service_timeout_hook_ref"):
            try:
                _href = getattr(self, _href_attr, None)
                if _href is not None:
                    self.unhook_method(_href)
                    setattr(self, _href_attr, None)
            except Exception:
                pass
        for _href in list(getattr(self, "_bg_notification_intent_hook_refs", None) or []):
            try:
                if _href is not None:
                    self.unhook_method(_href)
            except Exception:
                pass
        self._bg_notification_intent_hook_refs = []
        if self._badge_manager:
            try:
                self._badge_manager.cleanup()
            except Exception:
                pass
        try:
            self._flush_bots_now()
        except Exception:
            pass
        try:
            self.remove_menu_item('bot_builder_drawer')
        except Exception:
            pass
        pass

    def _get_storage_root(self):
        ctx = _get_context()
        if ctx is not None:
            try:
                base_dir = ctx.getFilesDir().getAbsolutePath()
            except Exception:
                base_dir = get_cache_dir()
        else:
            base_dir = get_cache_dir()
        root = os.path.join(base_dir, "bot_builder")
        os.makedirs(root, exist_ok=True)
        os.makedirs(os.path.join(root, "bots"), exist_ok=True)
        return root

    def _get_bot_dir(self, bot_id):
        d = os.path.join(self._get_storage_root(), "bots", str(bot_id))
        os.makedirs(d, exist_ok=True)
        return d

    def _get_bot_log_path(self, bot_id):
        return os.path.join(self._get_bot_dir(bot_id), "bot.log")

    def _plugin_log(self, level, msg):
        return

    def _bot_log(self, bot_id, level, msg):
        try:
            b = self._get_bot(bot_id)
            if b is not None:
                allowed = b.get("log_levels")
                if isinstance(allowed, list) and str(level).upper() not in [str(x).upper() for x in allowed]:
                    return
            p = self._get_bot_log_path(bot_id)
            try:
                if os.path.exists(p) and os.path.getsize(p) > 1048576:
                    with open(p, "rb") as rf:
                        rf.seek(-262144, os.SEEK_END)
                        tail = rf.read()
                    nl = tail.find(b"\n")
                    if nl >= 0:
                        tail = tail[nl + 1:]
                    with open(p, "wb") as wf:
                        wf.write(tail)
            except Exception:
                pass
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(p, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] [{level}] {msg}\n")
        except Exception:
            pass

    def _get_ssl_ctx(self):
        ctx = getattr(self, "_ssl_ctx", None)
        if ctx is None:
            ctx = ssl.create_default_context()
            self._ssl_ctx = ctx
        return ctx

    def _bots_file_path(self):
        return os.path.join(self._get_storage_root(), "bots_data.json")

    def _flush_bots_now(self):
        with self._bots_lock:
            timer = getattr(self, "_bots_save_timer", None)
            if timer is not None:
                try:
                    timer.cancel()
                except Exception:
                    pass
                self._bots_save_timer = None
            cache = getattr(self, "_bots_cache", None)
            if cache is None or not getattr(self, "_bots_dirty", False):
                return
            self._bots_dirty = False
            payload = json.dumps(cache, ensure_ascii=False)
            fpath = self._bots_file_path()
            tmp_p = fpath + ".tmp"
            try:
                with open(tmp_p, "w", encoding="utf-8") as f:
                    f.write(payload)
                os.replace(tmp_p, fpath)
            except Exception:
                try:
                    with open(fpath, "w", encoding="utf-8") as f:
                        f.write(payload)
                except Exception:
                    pass

    def _schedule_bots_flush(self):
        if getattr(self, "_bots_save_timer", None) is not None:
            return
        t = threading.Timer(0.6, self._flush_bots_now)
        t.daemon = True
        self._bots_save_timer = t
        t.start()

    def _load_bots(self):
        with self._bots_lock:
            cache = getattr(self, "_bots_cache", None)
            if cache is not None:
                return cache
            fpath = self._bots_file_path()
            if os.path.exists(fpath):
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if isinstance(data, list):
                        self._bots_cache = data
                        return self._bots_cache
                except Exception:
                    pass
            raw = self.get_setting("bots_data", "[]")
            if isinstance(raw, list):
                self._bots_cache = raw
                return self._bots_cache
            try:
                data = json.loads(raw or "[]")
                self._bots_cache = data if isinstance(data, list) else []
            except Exception:
                self._bots_cache = []
            return self._bots_cache

    def _save_bots(self, bots):
        with self._bots_lock:
            self._bots_cache = bots
            self._bots_dirty = True
            self._schedule_bots_flush()

    def _get_bot(self, bot_id):
        for b in self._load_bots():
            if str(b.get("id")) == str(bot_id):
                return b
        return None

    def _update_bot(self, bot_id, updater):
        with self._bots_lock:
            bots = self._load_bots()
            for i, b in enumerate(bots):
                if str(b.get("id")) == str(bot_id):
                    updater(b)
                    bots[i] = b
                    self._save_bots(bots)
                    return b
        return None

    def _reload_ui(self, delay_ms=0):
        def _do():
            try:
                PluginsController.getInstance().loadPluginSettings(str(self.id))
            except Exception as reload_error:
                pass
            try:
                frag = get_last_fragment()
                if frag and hasattr(frag, 'rebuildAllFragments'):
                    frag.rebuildAllFragments(True)
            except Exception as rebuild_error:
                pass
        try:
            delay = max(0, int(delay_ms or 0))
        except Exception:
            delay = 0
        if delay:
            run_on_ui_thread(_do, delay)
        else:
            run_on_ui_thread(_do)

    def _is_bot_running(self, bot_id):
        r = self._runners.get(str(bot_id))
        if not (r and r.get("running")):
            return False
        th = r.get("thread")
        if th is not None:
            try:
                if not th.is_alive():
                    r["running"] = False
                    if self._runners.get(str(bot_id)) is r:
                        self._runners.pop(str(bot_id), None)
                    return False
            except Exception:
                pass
        return True

    def _format_duration(self, seconds):
        s = max(0, int(seconds))
        d, s = divmod(s, 86400)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        parts = []
        if d:
            parts.append(f"{d}d")
        if h:
            parts.append(f"{h}h")
        if m:
            parts.append(f"{m}m")
        parts.append(f"{s}s")
        return " ".join(parts)

    def _sanitize_token(self, raw):
        s = re.sub(r"[\s\u200b-\u200d\ufeff]+", "", str(raw or ""))
        if "api.telegram.org/bot" in s:
            s = s.split("api.telegram.org/bot", 1)[1].split("/", 1)[0]
        if re.match(r"^bot\d+:", s, re.IGNORECASE):
            s = s[3:]
        return s

    def _tg_api_get(self, token, method, timeout=15):
        clean_tok = self._sanitize_token(token)
        url = f"https://api.telegram.org/bot{clean_tok}/{method}"
        last_err = None
        for attempt in range(3):
            req = urllib.request.Request(url, method="GET", headers={"Connection": "close"})
            try:
                ctx = ssl.create_default_context()
                with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if not data.get("ok"):
                    raise RuntimeError(data.get("description") or f"Telegram API error on {method}")
                return data.get("result")
            except urllib.error.HTTPError as he:
                body = ""
                try:
                    body = he.read().decode("utf-8", "replace")
                except Exception:
                    pass
                raise RuntimeError(f"HTTP {he.code}: {body or he.reason} (len={len(clean_tok)}, colon={':' in clean_tok})")
            except (ssl.SSLError, http.client.HTTPException, urllib.error.URLError, TimeoutError, OSError) as e:
                last_err = e
                if attempt < 2:
                    time.sleep(0.4 * (attempt + 1))
                    continue
                raise
        if last_err is not None:
            raise last_err
        raise RuntimeError(f"Telegram API request failed on {method}")

    def _download_bot_avatar(self, token, bot_user_id, bot_dir):
        try:
            photos = self._tg_api_get(token, f"getUserProfilePhotos?user_id={bot_user_id}&limit=1")
            items = photos.get("photos") or []
            if not items or not items[0]:
                return ""
            file_id = items[0][-1].get("file_id")
            if not file_id:
                return ""
            finfo = self._tg_api_get(token, f"getFile?file_id={file_id}")
            fpath = finfo.get("file_path")
            if not fpath:
                return ""
            dl_url = f"https://api.telegram.org/file/bot{token}/{fpath}"
            out_file = os.path.join(bot_dir, "avatar.jpg")
            for attempt in range(3):
                try:
                    req = urllib.request.Request(dl_url, method="GET", headers={"Connection": "close"})
                    ctx = ssl.create_default_context()
                    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                        raw_bytes = resp.read()
                    with open(out_file, "wb") as out:
                        out.write(raw_bytes)
                    return out_file
                except (ssl.SSLError, http.client.HTTPException, urllib.error.URLError, TimeoutError, OSError):
                    if attempt < 2:
                        time.sleep(0.4 * (attempt + 1))
                        continue
                    return ""
        except Exception:
            return ""

    def _add_bot_worker(self, token, sheet=None):
        try:
            me = self._tg_api_get(token, "getMe")
            bot_tg_id = me.get("id")
            name = me.get("first_name") or me.get("username") or "Bot"
            username = me.get("username") or ""
            desc = ""
            try:
                d_res = self._tg_api_get(token, "getMyDescription")
                desc = (d_res or {}).get("description") or ""
            except Exception:
                pass
            if not desc:
                try:
                    sd_res = self._tg_api_get(token, "getMyShortDescription")
                    desc = (sd_res or {}).get("short_description") or ""
                except Exception:
                    pass
            bot_id = uuid.uuid4().hex[:10]
            bot_dir = self._get_bot_dir(bot_id)
            avatar_path = self._download_bot_avatar(token, bot_tg_id, bot_dir)
            bot_obj = {
                "id": bot_id,
                "tg_id": bot_tg_id,
                "token": token,
                "name": name,
                "username": username,
                "description": desc,
                "avatar_path": avatar_path,
                "created_at": time.time(),
                "last_started_at": 0,
                "total_active_sec": 0,
                "handlers": {"commands": [], "texts": [], "callbacks": [], "links": []},
                "users": {},
            }
            bots = self._load_bots()
            bots.append(bot_obj)
            self._save_bots(bots)
            self._bot_log(bot_id, "INFO", f"Bot created: {name} (@{username})")
            pass
            if sheet is not None:
                run_on_ui_thread(lambda: sheet.dismiss())
            run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('bot_added', name=name)))
            self._reload_ui()
            self._maybe_start_first_bot_tour(bot_id, "regular")
        except Exception as e:
            err = str(e)
            if sheet is not None:
                run_on_ui_thread(lambda: sheet.dismiss())
            pass
            self._show_error_bulletin(self._t('bot_add_error'), err)

    def _change_bot_token_worker(self, bot_id, token, sheet=None):
        try:
            me = self._tg_api_get(token, "getMe", timeout=10)
            if not isinstance(me, dict) or not me.get("id"):
                raise ValueError(self._t('err_invalid_token'))
            old_bot = self._get_bot(bot_id) or {}
            old_token = str(old_bot.get("token") or "").strip()
            was_running = self._is_bot_running(bot_id)
            if was_running:
                self._stop_bot(bot_id, silent=True)
            old_av = str(old_bot.get("avatar_path") or "")
            if old_av and os.path.exists(old_av):
                try:
                    os.remove(old_av)
                except Exception:
                    pass
            new_data = {
                "token": token,
                "tg_id": me.get("id"),
                "name": me.get("first_name") or "Bot",
                "username": me.get("username") or "",
                "description": "",
                "avatar_path": "",
            }
            if old_bot.get("bot_type") == "custom_python" and old_token and old_token != token:
                old_code = str(old_bot.get("custom_code") or "")
                sb_dir_t = old_bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                bp_t = os.path.join(sb_dir_t, "bot.py")
                if not old_code and os.path.exists(bp_t):
                    try:
                        with open(bp_t, "r", encoding="utf-8", errors="replace") as bf:
                            old_code = bf.read()
                    except Exception:
                        pass
                if old_code:
                    new_code = old_code.replace(old_token, token)
                    new_data["custom_code"] = new_code
                    try:
                        os.makedirs(sb_dir_t, exist_ok=True)
                        with open(bp_t, "w", encoding="utf-8") as bf:
                            bf.write(new_code)
                    except Exception:
                        pass
            self._enrich_bot_from_token(token, bot_id, new_data)
            self._update_bot(bot_id, lambda b: b.update(new_data))
            if hasattr(self, "_enriched_bot_ids"):
                self._enriched_bot_ids.discard(str(bot_id))
            self._bot_log(bot_id, "INFO", f"Bot token updated -> @{new_data.get('username')}")
            def _done():
                try:
                    if sheet is not None:
                        sheet.dismiss()
                except Exception:
                    pass
                BulletinHelper.show_success(self._t('token_updated'))
                self._reload_ui()
            run_on_ui_thread(_done)
        except Exception as e:
            def _fail():
                try:
                    if sheet is not None:
                        sheet.dismiss()
                except Exception:
                    pass
                self._show_error_bulletin(self._t('bot_add_error'), str(e))
            run_on_ui_thread(_fail)

    def _is_ayugram_client(self):
        try:
            ctx = ApplicationLoader.applicationContext
            if ctx is None:
                return False
            if "ayu" in str(ctx.getPackageName() or "").lower():
                return True
            try:
                ai = ctx.getApplicationInfo()
                if "ayu" in str(ai.className or "").lower() or "ayu" in str(ai.dataDir or "").lower():
                    return True
                label = str(ctx.getPackageManager().getApplicationLabel(ai) or "").lower()
                if "ayu" in label:
                    return True
            except Exception:
                pass
            try:
                BV = find_class("org.telegram.messenger.BuildVars")
                if BV is not None:
                    for fld in BV.getDeclaredFields():
                        try:
                            if str(fld.getType().getName()) != "java.lang.String":
                                continue
                            fld.setAccessible(True)
                            val = fld.get(None)
                            if val is not None and "ayu" in str(val).lower():
                                return True
                        except Exception:
                            continue
            except Exception:
                pass
            return False
        except Exception:
            return False

    def _is_exteragram_client(self):
        try:
            ctx = ApplicationLoader.applicationContext
            if ctx is None:
                return False
            try:
                package_name = str(ctx.getPackageName() or "").lower()
                if package_name == "com.exteragram.messenger" or package_name.startswith("com.exteragram."):
                    return True
            except Exception:
                pass
            try:
                label = str(ctx.getPackageManager().getApplicationLabel(ctx.getApplicationInfo()) or "").lower()
                if "exteragram" in label:
                    return True
            except Exception:
                pass
            try:
                return (find_class("com.exteragram.messenger.ExteraConfig") is not None
                        and find_class("com.exteragram.messenger.plugins.PluginsController") is not None)
            except Exception:
                return False
        except Exception:
            return False

    def _find_java_method(self, class_name, method_name, param_types=()):
        want = tuple(str(p) for p in (param_types or ()))
        try:
            from hook_utils import get_method
            m = get_method(str(class_name), str(method_name), *want)
            if m is not None:
                try:
                    m.setAccessible(True)
                except Exception:
                    pass
                return m
        except Exception:
            pass
        try:
            from java import jclass
            cur_cls = None
            try:
                cur_cls = jclass("java.lang.Class").forName(str(class_name))
            except Exception:
                cur_cls = None
            if cur_cls is None:
                cls = find_class(str(class_name))
                if cls is not None:
                    cur_cls = cls.class_ if hasattr(cls, "class_") else cls
            while cur_cls is not None:
                try:
                    methods = cur_cls.getDeclaredMethods()
                except Exception:
                    methods = ()
                for m in methods:
                    try:
                        if str(m.getName()) != str(method_name):
                            continue
                        ps = tuple(str(p.getName()) for p in m.getParameterTypes())
                        if ps == want:
                            try:
                                m.setAccessible(True)
                            except Exception:
                                pass
                            return m
                    except Exception:
                        continue
                try:
                    cur_cls = cur_cls.getSuperclass()
                except Exception:
                    break
            return None
        except Exception:
            return None

    def _bg_dbg(self, msg):
        return

    def _install_background_service_hooks(self):
        if not self._is_exteragram_client():
            return False
        with self._bg_service_hook_lock:
            if self._bg_service_start_hook_ref is not None:
                return True

            start_method = self._find_java_method(
                "org.telegram.messenger.NotificationsService",
                "onStartCommand",
                ("android.content.Intent", "int", "int")
            )
            if start_method is None:
                self._bg_dbg("NotificationsService.onStartCommand NOT FOUND")
                raise RuntimeError("NotificationsService.onStartCommand was not found")

            plugin = self
            class _BackgroundServiceStartHook(MethodHook):
                def after_hooked_method(self, param):
                    try:
                        service = param.thisObject
                        intent = param.args[0] if param.args else None
                        action = str(intent.getAction() or "") if intent is not None else ""
                        if action:
                            plugin._bg_dbg(f"onStartCommand action={action}")
                        if action == plugin._BG_NOTIFICATION_DISABLE_ACTION:
                            plugin._bg_dbg("DISABLE action received in onStartCommand -> stopping all bots")
                            plugin._stop_all_bots()
                            plugin._cancel_background_notifications()
                            try:
                                run_on_ui_thread(lambda: plugin._reload_ui())
                            except Exception:
                                pass
                            return
                        plugin._bg_service_instance = service
                        if plugin.get_setting('background_work_exteragram', False) and plugin._has_running_bots():
                            plugin._promote_background_service(service)
                        else:
                            plugin._demote_background_service(service)
                    except Exception as hook_error:
                        plugin._bg_dbg(f"onStartCommand hook error: {hook_error}")
                        pass
                        if plugin.get_setting('background_work_exteragram', False) and plugin._has_running_bots():
                            plugin._background_service_start_failed(hook_error)

            self._bg_service_start_hook_ref = self.hook_method(start_method, _BackgroundServiceStartHook())
            if self._bg_service_start_hook_ref is None:
                raise RuntimeError("Could not register NotificationsService hook")
            try:
                sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            except Exception:
                sdk_int = 0
            if sdk_int >= 35 and self._bg_service_timeout_hook_ref is None:
                timeout_method = self._find_java_method("android.app.Service", "onTimeout", ("int", "int"))
                if timeout_method is None:
                    try:
                        self.unhook_method(self._bg_service_start_hook_ref)
                    except Exception:
                        pass
                    self._bg_service_start_hook_ref = None
                    raise RuntimeError(self._t('background_work_not_supported'))

                class _BackgroundServiceTimeoutHook(MethodHook):
                    def before_hooked_method(self, param):
                        try:
                            service = param.thisObject
                            class_name = str(service.getClass().getName()) if service is not None else ""
                            if class_name != "org.telegram.messenger.NotificationsService":
                                return
                            plugin._handle_background_service_timeout(service)
                            param.setResult(None)
                        except Exception as timeout_error:
                            pass
                            try:
                                param.thisObject.stopSelf()
                                param.setResult(None)
                            except Exception:
                                pass

                self._bg_service_timeout_hook_ref = self.hook_method(timeout_method, _BackgroundServiceTimeoutHook())
                if self._bg_service_timeout_hook_ref is None:
                    try:
                        self.unhook_method(self._bg_service_start_hook_ref)
                    except Exception:
                        pass
                    self._bg_service_start_hook_ref = None
                    raise RuntimeError(self._t('background_work_not_supported'))
        return True

    def _ensure_bg_disable_receiver(self, context):
        if getattr(self, "_bg_disable_receiver", None) is not None:
            return
        try:
            BroadcastReceiverCls = find_class("android.content.BroadcastReceiver")
            IntentFilterCls = find_class("android.content.IntentFilter")
            if BroadcastReceiverCls is None or IntentFilterCls is None:
                return
            plugin_ref = self
            class _BgDisableReceiver(dynamic_proxy(BroadcastReceiverCls)):
                def onReceive(self_r, ctx, intent):
                    try:
                        plugin_ref._stop_all_bots()
                        plugin_ref._cancel_background_notifications()
                        try:
                            run_on_ui_thread(lambda: plugin_ref._reload_ui())
                        except Exception:
                            pass
                    except Exception as err:
                        pass
            rx = _BgDisableReceiver()
            self._bg_disable_receiver = rx
            filt = IntentFilterCls(str(self._BG_NOTIFICATION_DISABLE_ACTION))
            sdk_int = int(find_class("android.os.Build$VERSION").SDK_INT)
            if sdk_int >= 33:
                context.registerReceiver(rx, filt, 4)
            else:
                context.registerReceiver(rx, filt)
        except Exception as rx_err:
            pass

    def _background_notification_pending_intent(self, context, action, request_code):
        from java import jclass
        sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
        PendingIntent = jclass("android.app.PendingIntent")
        pending_flags = int(PendingIntent.FLAG_UPDATE_CURRENT)
        if sdk_int >= 23:
            pending_flags |= int(PendingIntent.FLAG_IMMUTABLE)
        if action == self._BG_NOTIFICATION_DISABLE_ACTION:
            try:
                NotificationsServiceClass = jclass("org.telegram.messenger.NotificationsService")
                svc_intent = Intent(context, NotificationsServiceClass)
                svc_intent.setAction(str(action))
                return PendingIntent.getService(context, int(request_code), svc_intent, pending_flags)
            except Exception as svc_err:
                pass
        LaunchActivityClass = jclass("org.telegram.ui.LaunchActivity")
        intent = Intent(context, LaunchActivityClass)
        flags_activity = (
            int(Intent.FLAG_ACTIVITY_NEW_TASK)
            | int(Intent.FLAG_ACTIVITY_CLEAR_TOP)
            | int(Intent.FLAG_ACTIVITY_SINGLE_TOP)
        )
        intent.addFlags(flags_activity)
        return PendingIntent.getActivity(context, int(request_code), intent, pending_flags)

    def _add_background_notification_actions(self, builder, context):
        try:
            open_intent = self._background_notification_pending_intent(
                context, "", 940961
            )
            builder.setContentIntent(open_intent)
        except Exception as open_error:
            pass
        try:
            disable_intent = self._background_notification_pending_intent(
                context, self._BG_NOTIFICATION_DISABLE_ACTION, 940962
            )
            builder.addAction(0, self._t('background_work_disable_action'), disable_intent)
        except Exception as action_error:
            pass

    def _background_service_notification(self, context):
        from java import jclass
        sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
        channel_id = "bot_builder_background"
        manager = context.getSystemService("notification")
        if sdk_int >= 26:
            Channel = jclass("android.app.NotificationChannel")
            NotificationManager = jclass("android.app.NotificationManager")
            channel = Channel(channel_id, self._t('background_work_section'), int(NotificationManager.IMPORTANCE_LOW))
            channel.setDescription(self._t('background_work_toggle'))
            channel.setShowBadge(False)
            manager.createNotificationChannel(channel)

        NotificationBuilder = jclass("android.app.Notification$Builder")
        if sdk_int >= 26:
            builder = NotificationBuilder(context, channel_id)
        else:
            builder = NotificationBuilder(context)
            try:
                builder.setPriority(-1)
            except Exception:
                pass
        try:
            icon_id = int(jclass("android.R$drawable").stat_notify_sync)
        except Exception:
            icon_id = int(context.getApplicationInfo().icon)
        active_count = sum(1 for runner in list(self._runners.values()) if runner.get("running"))
        if active_count:
            content = self._t('background_work_notification_active', count=active_count)
        else:
            content = self._t('background_work_notification_ready')
        builder.setSmallIcon(icon_id)
        builder.setContentTitle("Bot Builder")
        builder.setContentText(content)
        builder.setOngoing(True)
        builder.setOnlyAlertOnce(True)
        builder.setShowWhen(False)
        self._add_background_notification_actions(builder, context)
        try:
            Notification = jclass("android.app.Notification")
            builder.setCategory(str(Notification.CATEGORY_SERVICE))
        except Exception:
            pass
        return builder.build()

    def _post_background_timeout_notification(self, context=None):
        try:
            from java import jclass
            context = context or ApplicationLoader.applicationContext
            if context is None:
                return False
            sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            channel_id = "bot_builder_background_timeout"
            manager = context.getSystemService("notification")
            if sdk_int >= 26:
                Channel = jclass("android.app.NotificationChannel")
                NotificationManager = jclass("android.app.NotificationManager")
                channel = Channel(
                    channel_id,
                    self._t('background_work_timeout_title'),
                    int(NotificationManager.IMPORTANCE_DEFAULT)
                )
                channel.setDescription(self._t('background_work_timeout_notification'))
                channel.setShowBadge(False)
                manager.createNotificationChannel(channel)
                builder = jclass("android.app.Notification$Builder")(context, channel_id)
            else:
                builder = jclass("android.app.Notification$Builder")(context)
                try:
                    builder.setPriority(0)
                except Exception:
                    pass
            try:
                icon_id = int(jclass("android.R$drawable").stat_notify_sync)
            except Exception:
                icon_id = int(context.getApplicationInfo().icon)
            builder.setSmallIcon(icon_id)
            builder.setContentTitle(self._t('background_work_timeout_title'))
            builder.setContentText(self._t('background_work_timeout_notification'))
            builder.setOngoing(False)
            builder.setAutoCancel(False)
            builder.setOnlyAlertOnce(True)
            builder.setShowWhen(True)
            self._add_background_notification_actions(builder, context)
            try:
                builder.setCategory(str(jclass("android.app.Notification").CATEGORY_STATUS))
            except Exception:
                pass
            manager.notify(94097, builder.build())
            return True
        except Exception as notification_error:
            pass
            return False

    def _cancel_background_notifications(self):
        try:
            context = ApplicationLoader.applicationContext
            if context is None:
                return
            manager = context.getSystemService("notification")
            manager.cancel(94096)
            manager.cancel(94097)
        except Exception as cancel_error:
            pass

    def _has_running_bots(self):
        try:
            return any(bool(runner.get("running")) for runner in list(self._runners.values()))
        except Exception:
            return False

    def _sync_ayugram_notification(self, show_if_idle=False):
        if not self._is_ayugram_client():
            return False
        if not self.get_setting('background_work_ayugram_notifications', False):
            self._cancel_background_notifications()
            return False
        if not self._has_running_bots() and not show_if_idle:
            self._cancel_background_notifications()
            return False
        try:
            ctx_n = ApplicationLoader.applicationContext
            if ctx_n is None:
                return False
            mgr = ctx_n.getSystemService("notification")
            if mgr is None:
                return False
            try:
                if hasattr(mgr, "areNotificationsEnabled") and not bool(mgr.areNotificationsEnabled()):
                    msg = self._t('ayugram_notif_disabled_android')
                    run_on_ui_thread(lambda m=msg: BulletinHelper.show_error(m))
                    return False
            except Exception:
                pass
            try:
                self._install_background_service_hooks()
            except Exception:
                pass
            notif = self._background_service_notification(ctx_n)
            if notif is None:
                return False
            mgr.notify(94096, notif)
            return True
        except Exception:
            return False

    def _promote_background_service(self, service):
        if service is None or not self.get_setting('background_work_exteragram', False) or not self._has_running_bots():
            return False
        with self._bg_service_hook_lock:
            if self._bg_service_promoting:
                return False
            self._bg_service_promoting = True
        try:
            from java import jclass
            sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            try:
                service.getSystemService("notification").cancel(94097)
            except Exception:
                pass
            notification = self._background_service_notification(service)
            notification_id = 94096
            if sdk_int >= 29:
                ServiceInfo = jclass("android.content.pm.ServiceInfo")
                service.startForeground(
                    notification_id,
                    notification,
                    int(ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
                )
            else:
                service.startForeground(notification_id, notification)
            self._bg_service_instance = service
            self._bg_service_is_foreground = True
            pass
            self._bg_service_confirmed = True
            if getattr(self, "_bg_service_announce_enabled", False):
                self._bg_service_announce_enabled = False
                run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('background_work_enabled')))
            return True
        finally:
            with self._bg_service_hook_lock:
                self._bg_service_promoting = False

    def _refresh_background_service_notification(self):
        if self._is_ayugram_client():
            return self._sync_ayugram_notification()
        if not self._has_running_bots():
            self._demote_background_service(self._bg_service_instance)
            self._cancel_background_notifications()
            return False
        service = self._bg_service_instance
        if service is None or not self.get_setting('background_work_exteragram', False):
            return False
        try:
            manager = service.getSystemService("notification")
            manager.notify(94096, self._background_service_notification(service))
            return True
        except Exception as refresh_error:
            pass
            return False

    def _demote_background_service(self, service=None):
        service = service or self._bg_service_instance
        if service is None:
            return False
        try:
            sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            if sdk_int >= 24:
                service.stopForeground(1)
            else:
                service.stopForeground(True)
            self._bg_service_is_foreground = False
            return True
        except Exception as demote_error:
            pass
            return False

    def _capture_native_background_preference(self):
        prefs = MessagesController.getGlobalNotificationsSettings()
        has_key = bool(prefs.contains("pushService"))
        old_value = bool(prefs.getBoolean("pushService", True)) if has_key else False
        return {"has_pushService": has_key, "pushService": old_value}

    def _set_native_background_preference(self, enabled):
        prefs = MessagesController.getGlobalNotificationsSettings()
        prefs.edit().putBoolean("pushService", bool(enabled)).apply()

    def _restore_native_background_preference(self):
        raw = self.get_setting("background_work_pref_snapshot", "")
        snapshot = None
        try:
            snapshot = json.loads(str(raw)) if raw else None
        except Exception:
            snapshot = None
        if not isinstance(snapshot, dict):
            return
        prefs = MessagesController.getGlobalNotificationsSettings()
        still_forced_by_plugin = bool(prefs.contains("pushService") and prefs.getBoolean("pushService", False))
        if still_forced_by_plugin:
            editor = prefs.edit()
            if snapshot.get("has_pushService"):
                editor.putBoolean("pushService", bool(snapshot.get("pushService", False)))
            else:
                editor.remove("pushService")
            editor.apply()
        self.set_setting("background_work_pref_snapshot", "")

    def _start_native_background_service(self):
        context = ApplicationLoader.applicationContext
        if context is None:
            raise RuntimeError("Application context is unavailable")
        from hook_utils import java_class
        service_class = java_class("org.telegram.messenger.NotificationsService")
        if service_class is None:
            raise RuntimeError("ExteraGram NotificationsService is unavailable")
        from android.content import Intent
        from java import jclass
        intent = Intent(context, service_class)
        context.startService(intent)

    def _start_background_service_watchdog(self):
        self._bg_service_confirmed = False
        def _check():
            time.sleep(6.0)
            if (self.get_setting('background_work_exteragram', False)
                    and self._has_running_bots()
                    and not self._bg_service_is_foreground
                    and not self._bg_service_confirmed):
                self._background_service_start_failed(RuntimeError("NotificationsService did not enter foreground state"))
        threading.Thread(target=_check, name="BotBuilderBgWatchdog", daemon=True).start()

    def _ensure_background_service_running(self):
        if not self.get_setting('background_work_exteragram', False) or not self._is_exteragram_client():
            return False
        try:
            self._install_background_service_hooks()
            self._set_native_background_preference(True)
            self._start_background_service_watchdog()
            self._start_native_background_service()
            return True
        except Exception as ensure_error:
            pass
            return False

    def _background_service_start_failed(self, error):
        try:
            self._demote_background_service(self._bg_service_instance)
            self.set_setting('background_work_exteragram', False)
            self._restore_native_background_preference()
            try:
                ApplicationLoader.startPushService()
            except Exception:
                pass
        except Exception:
            pass
        try:
            err_msg = str(error)[:220]
            run_on_ui_thread(lambda e=err_msg: BulletinHelper.show_error(
                self._t('background_work_error', error=e)
            ))
        except Exception:
            pass

    def _handle_background_service_timeout(self, service):
        try:
            try:
                service.stopForeground(1)
                self._bg_service_is_foreground = False
            except Exception:
                pass
            try:
                service.stopSelf()
            except Exception:
                pass
            pass
            self.set_setting('background_work_exteragram', False)
            self._stop_all_bots()
            self._restore_native_background_preference()
            try:
                ApplicationLoader.startPushService()
            except Exception as push_error:
                pass
            self._bg_service_instance = None
            self._bg_service_confirmed = False
            self._post_background_timeout_notification(service)
            run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('background_work_timeout')))
        except Exception as timeout_error:
            pass
            try:
                service.stopSelf()
            except Exception:
                pass
            try:
                self._post_background_timeout_notification(service)
            except Exception:
                pass

    def _launch_android_settings_intent(self, context, intent):
        from java import jclass
        Intent = jclass("android.content.Intent")
        activity = None
        try:
            frag = get_last_fragment()
            if frag is not None:
                activity = frag.getParentActivity()
        except Exception:
            activity = None
        if activity is None:
            try:
                activity = getattr(LaunchActivity, "instance", None)
            except Exception:
                activity = None
        if activity is not None:
            activity.startActivity(intent)
        else:
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)

    def _is_ignoring_battery_optimizations(self):
        try:
            from java import jclass
            sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            if sdk_int < 23:
                return True
            context = ApplicationLoader.applicationContext
            if context is None:
                return True
            pm = context.getSystemService("power")
            if pm is None:
                return True
            return bool(pm.isIgnoringBatteryOptimizations(str(context.getPackageName())))
        except Exception:
            return True

    def _request_ignore_battery_optimizations(self):
        try:
            from java import jclass
            sdk_int = int(jclass("android.os.Build$VERSION").SDK_INT)
            if sdk_int < 23:
                return False
            context = ApplicationLoader.applicationContext
            if context is None:
                return False
            pkg = str(context.getPackageName())
            pm = context.getSystemService("power")
            if pm is not None and pm.isIgnoringBatteryOptimizations(pkg):
                pass
                return False
            Intent = jclass("android.content.Intent")
            Uri = jclass("android.net.Uri")
            Settings = jclass("android.provider.Settings")
            PackageManager = jclass("android.content.pm.PackageManager")
            pkg_mgr = context.getPackageManager()
            has_perm = False
            try:
                has_perm = (
                    int(context.checkSelfPermission("android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS"))
                    == int(PackageManager.PERMISSION_GRANTED)
                )
            except Exception:
                has_perm = False
            pass
            if has_perm:
                try:
                    direct_intent = Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS)
                    direct_intent.setData(Uri.parse(f"package:{pkg}"))
                    if pkg_mgr is None or direct_intent.resolveActivity(pkg_mgr) is not None:
                        self._launch_android_settings_intent(context, direct_intent)
                        return True
                except Exception as direct_error:
                    pass
            try:
                details_intent = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS)
                details_intent.setData(Uri.parse(f"package:{pkg}"))
                self._launch_android_settings_intent(context, details_intent)
                BulletinHelper.show_info(self._t('bg_battery_hint'))
                return True
            except Exception as details_error:
                pass
            list_intent = Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)
            self._launch_android_settings_intent(context, list_intent)
            BulletinHelper.show_info(self._t('bg_battery_hint'))
            return True
        except Exception as error:
            pass
            return False

    def _enable_background_work(self):
        if not self._is_exteragram_client():
            raise RuntimeError("This option is available only in exteraGram")
        self._install_background_service_hooks()
        raw_snapshot = self.get_setting("background_work_pref_snapshot", "")
        if not raw_snapshot:
            snapshot = self._capture_native_background_preference()
            self.set_setting("background_work_pref_snapshot", json.dumps(snapshot, ensure_ascii=False))
        self.set_setting('background_work_exteragram', True)
        self._bg_service_announce_enabled = True
        self._set_native_background_preference(True)
        self._start_background_service_watchdog()
        self._start_native_background_service()
        if not self._is_ignoring_battery_optimizations():
            run_on_ui_thread(self._show_battery_optimization_prompt, 350)
        return True

    def _disable_background_work(self, show_message=True, persist_setting=True):
        if persist_setting:
            self.set_setting('background_work_exteragram', False)
        self._bg_service_announce_enabled = False
        try:
            self._demote_background_service(self._bg_service_instance)
        except Exception:
            pass
        self._cancel_background_notifications()
        self._restore_native_background_preference()
        try:
            ApplicationLoader.startPushService()
        except Exception:
            pass
        if show_message:
            try:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('background_work_disabled')))
            except Exception:
                pass
        return True

    def _on_background_work_change(self, new_value):
        try:
            if bool(new_value):
                self._enable_background_work()
            else:
                self._disable_background_work(show_message=True)
        except Exception as error:
            self.set_setting('background_work_exteragram', False)
            try:
                self._restore_native_background_preference()
                ApplicationLoader.startPushService()
            except Exception:
                pass
            err_msg = str(error)[:220]
            pass
            run_on_ui_thread(lambda e=err_msg: BulletinHelper.show_error(
                self._t('background_work_error', error=e)
            ))

    def _create_new_handler(self, bot_id, h_type):
        bot = self._get_bot(bot_id)
        existing = (bot.get("handlers") or {}).get(h_type, []) if bot else []
        if existing:
            last_h = existing[-1]
            expected_def = "start" if (h_type == "commands" and len(existing) == 1) else ""
            is_def_trig = str(last_h.get("trigger") or "") in (expected_def, "")
            is_def_text = not str(last_h.get("text") or "").strip()
            is_def_btns = not (last_h.get("buttons") or [])
            if is_def_trig and is_def_text and is_def_btns:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                return
        default_trig = "start" if (h_type == "commands" and len(existing) == 0) else ""
        hid = uuid.uuid4().hex[:8]
        new_h = {
            "id": hid,
            "trigger": default_trig,
            "text": "",
            "source": "",
            "entities": [],
            "rich_photos": [],
            "rich_documents": [],
            "replace_message": False,
            "buttons": [],
        }
        def _upd(b):
            hs = b.setdefault("handlers", {}).setdefault(h_type, [])
            hs.append(new_h)
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Created {h_type} handler {hid}")
        self._reload_ui()

    def _update_trigger_value(self, bot_id, h_type, h_id, value):
        if h_type == "texts" and str(value or "").strip() == "":
            bot = self._get_bot(bot_id)
            others = (bot.get("handlers") or {}).get("texts", []) if bot else []
            if any(str(x.get("id")) != str(h_id) and str(x.get("trigger") or "").strip() == "" for x in others):
                self._show_error_bulletin(self._t('only_one_any_text_trigger'))
                return
        self._update_handler_field(bot_id, h_type, h_id, "trigger", value)

    def _update_handler_field(self, bot_id, h_type, h_id, field, value):
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    h[field] = value
                    break
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Updated {h_type}/{h_id} field {field}")

    def _add_handler_button(self, bot_id, h_type, h_id):
        bot = self._get_bot(bot_id)
        if bot:
            for h in (bot.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    btns = h.get("buttons") or []
                    if btns:
                        lb = btns[-1]
                        is_def = (
                            str(lb.get("text") or "") in (t('default_button_text', lang='ru'), t('default_button_text', lang='en'), "")
                            and lb.get("type", "inline") == "inline"
                            and str(lb.get("value") or "") == ""
                            and lb.get("color", "default") == "default"
                            and not bool(lb.get("same_row", False))
                        )
                        if is_def:
                            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                            return
                    break
        default_button_text = self._t('default_button_text')
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    h.setdefault("buttons", []).append({
                        "text": default_button_text,
                        "type": "inline",
                        "value": "",
                        "color": "default",
                        "same_row": False,
                    })
                    break
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Added button to {h_type}/{h_id}")
        self._reload_ui()

    def _update_button_field(self, bot_id, h_type, h_id, idx, field, value):
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    btns = h.get("buttons") or []
                    if 0 <= idx < len(btns):
                        btns[idx][field] = value
                    break
        self._update_bot(bot_id, _upd)

    def _update_button_type(self, bot_id, h_type, h_id, idx, val):
        types = ["inline", "reply", "in_message"]
        new_type = types[int(val)] if 0 <= int(val) < len(types) else "inline"
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    btns = h.get("buttons") or []
                    if 0 <= idx < len(btns):
                        btns[idx]["type"] = new_type
                        btns[idx]["sub_action"] = "none" if new_type == "reply" else "callback"
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _update_button_sub(self, bot_id, h_type, h_id, idx, sub_val):
        self._update_button_field(bot_id, h_type, h_id, idx, "sub_action", sub_val)
        self._reload_ui()

    def _delete_handler_button(self, bot_id, h_type, h_id, idx):
        removed = [None]
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    btns = h.get("buttons") or []
                    if 0 <= idx < len(btns):
                        removed[0] = dict(btns.pop(idx))
                    break
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Deleted button {idx} in {h_type}/{h_id}")
        self._reload_ui()
        if removed[0] is not None:
            def on_undo():
                def _rest(b):
                    for h in (b.get("handlers") or {}).get(h_type, []):
                        if str(h.get("id")) == str(h_id):
                            btns = h.setdefault("buttons", [])
                            btns.insert(max(0, min(idx, len(btns))), removed[0])
                            break
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(
                self._t('button_deleted', n=idx + 1),
                getattr(R_tg.raw, 'done', 0),
                self._t('undo'),
                on_undo,
                None
            ))

    def _confirm_delete_handler(self, bot_id, h_type, h_id, num):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_handler_title'))
        builder.set_message(self._t('delete_handler_confirm', n=num))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_handler(bot_id, h_type, h_id, finish_frag=False, num=num)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_delete_button(self, bot_id, h_type, h_id, idx):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_button_title'))
        builder.set_message(self._t('delete_button_confirm', n=idx + 1))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_handler_button(bot_id, h_type, h_id, idx)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _delete_handler(self, bot_id, h_type, h_id, finish_frag=True, num=1):
        removed = [None, -1]
        def _upd(b):
            hs = (b.get("handlers") or {}).get(h_type, [])
            for i, h in enumerate(hs):
                if str(h.get("id")) == str(h_id):
                    removed[0] = dict(h)
                    removed[1] = i
                    break
            b["handlers"][h_type] = [h for h in hs if str(h.get("id")) != str(h_id)]
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Deleted {h_type} handler {h_id}")
        if finish_frag:
            try:
                frag = get_last_fragment()
                if frag:
                    frag.finishFragment()
            except Exception:
                pass
        self._reload_ui()
        if removed[0] is not None:
            def on_undo():
                def _rest(b):
                    hs = b.setdefault("handlers", {}).setdefault(h_type, [])
                    idx_ins = max(0, min(removed[1], len(hs)))
                    hs.insert(idx_ins, removed[0])
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(
                self._t('handler_deleted', n=num),
                getattr(R_tg.raw, 'done', 0),
                self._t('undo'),
                on_undo,
                None
            ))

    def _edit_handler_message_text(self, bot_id, h_type, h_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        cur_text = ""
        for h in (bot.get("handlers") or {}).get(h_type, []):
            if str(h.get("id")) == str(h_id):
                cur_text = str(h.get("text") or "")
                break
        def _on_saved(plain, html_src="", p_paths=None, d_paths=None, meta=None):
            self._save_rich_payload_to_handler(bot_id, h_type, h_id, plain, html_src, p_paths, d_paths, meta)
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('message_text'))
        dp = AndroidUtilities.dp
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
        edit.setText(cur_text)
        edit.setSingleLine(False)
        edit.setMinLines(4)
        edit.setMaxLines(12)
        try:
            edit.setBackgroundDrawable(None)
            edit.setTextColor(Theme.getColor(Theme.key_dialogTextBlack))
            edit.setHintTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteHintText))
        except Exception:
            pass
        input_box.addView(edit, LayoutHelper.createLinear(-1, -2))
        wrap = FrameLayout(act)
        wrap.setPadding(dp(24), dp(8), dp(24), dp(8))
        wrap.addView(input_box, LayoutHelper.createFrame(-1, -2))
        builder.set_view(wrap)
        def on_ok(d, w):
            val = str(edit.getText() or "")
            try:
                d.dismiss()
            except Exception:
                pass
            _on_saved(val)
        builder.set_positive_button(self._t('save'), on_ok)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        builder.show()

    def _open_botfather_webapp(self, username=None, tg_id=None):
        try:
            bid = str(tg_id or "").strip()
            url = f"https://webappinternal.telegram.org/botfather/bot/{bid}" if bid else "https://t.me/BotFather?startapp"
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if bid and act is not None:
                try:
                    SheetCls = find_class("org.telegram.ui.bots.BotWebViewSheet")
                    PropsCls = find_class("org.telegram.ui.bots.WebViewRequestProps")
                    if SheetCls is not None and PropsCls is not None:
                        acc = int(UserConfig.selectedAccount)
                        prov = frag.getResourceProvider() if hasattr(frag, "getResourceProvider") else None
                        sheet = SheetCls(act, prov)
                        props = None
                        for m in PropsCls.getClass().getDeclaredMethods():
                            if m.getName() == "of":
                                pts = m.getParameterTypes()
                                if len(pts) >= 5:
                                    try:
                                        props = PropsCls.of(jint(acc), jlong(93372553), "BotFather", url, jint(0), None, jint(0), False, None, False, None, None, jint(0), False, False)
                                        break
                                    except Exception:
                                        pass
                        if props is not None:
                            sheet.requestWebView(act, props)
                            sheet.show()
                            return
                except Exception:
                    pass
                _open_url_in_telegram(f"https://t.me/BotFather?startapp=bot-{bid}")
                return
            _open_url_in_telegram(url)
        except Exception as e:
            self._show_error_bulletin(self._t('botfather_open_error'), str(e))

    def _toggle_cmd_menu(self, bot_id, h_type, h_id, val):
        self._update_handler_field(bot_id, h_type, h_id, "show_in_menu", bool(val))
        self._reload_ui()

    def _save_rich_payload_to_handler(self, bot_id, h_type, h_id, plain_text, html_source="", photo_paths=None, doc_paths=None, media_meta=None):
        def _upd(b):
            for h in (b.get("handlers") or {}).get(h_type, []):
                if str(h.get("id")) == str(h_id):
                    h["text"] = str(plain_text or "")
                    h["source"] = str(html_source or "")
                    if photo_paths is not None:
                        h["rich_photos"] = list(photo_paths)
                    if doc_paths is not None:
                        h["rich_documents"] = list(doc_paths)
                    if media_meta is not None:
                        h["rich_media"] = media_meta
                    break
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Saved rich message to {h_type}/{h_id}")

    def _check_bot_start_conflicts(self, bot_id, bot):
        tok = self._sanitize_token(bot.get("token") or "")
        for other_id, r in list(self._runners.items()):
            if str(other_id) != str(bot_id) and r.get("running"):
                ob = self._get_bot(other_id)
                if ob and self._sanitize_token(ob.get("token") or "") == tok:
                    return self._t('err_duplicate_token')
        hs = bot.get("handlers") or {}
        for kind in ("commands", "texts", "callbacks", "links"):
            seen = set()
            empty_txt_count = 0
            for h in hs.get(kind, []):
                trig = str(h.get("trigger") or "").strip()
                if kind == "commands":
                    trig = trig.lstrip("/").lower()
                if not trig:
                    if kind == "texts":
                        empty_txt_count += 1
                        if empty_txt_count > 1:
                            return self._t('only_one_any_text_trigger')
                    continue
                if trig in seen:
                    return self._t('err_handler_conflict', trig=trig, kind=kind)
                seen.add(trig)
                btns = h.get("buttons") or []
                has_in = any(b.get("type", "inline") == "inline" for b in btns)
                has_rp = any(b.get("type", "inline") == "reply" for b in btns)
                if has_in and has_rp:
                    return self._t('err_mixed_keyboards', trig=trig or "#")
        return None

    def _start_bot(self, bot_id):
        if self._is_bot_running(bot_id):
            return
        bot = self._get_bot(bot_id)
        if not bot:
            return
        if bot.get("bot_type") != "custom_python":
            conflict_err = self._check_bot_start_conflicts(bot_id, bot)
            if conflict_err:
                self._bot_log(bot_id, "ERROR", conflict_err)
                self._show_error_bulletin(conflict_err)
                return
            sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
            deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
            files_dir = bot.get("files_dir") or os.path.join(sb_dir, "files")
            for _d in (sb_dir, deps_dir, files_dir):
                try:
                    os.makedirs(_d, exist_ok=True)
                except Exception:
                    pass
            self._update_bot(bot_id, lambda b, _sd=sb_dir, _dd=deps_dir, _fd=files_dir: b.update({
                "sandbox_dir": _sd,
                "deps_dir": _dd,
                "files_dir": _fd,
            }))
        stop_event = threading.Event()
        runner = {
            "running": True,
            "stop_event": stop_event,
            "started_at": time.time(),
            "update_sem": threading.Semaphore(8),
        }
        self._runners[str(bot_id)] = runner
        self._update_bot(bot_id, lambda b: b.update({"last_started_at": time.time()}))
        self._bot_log(bot_id, "INFO", f"Bot starting: {bot.get('name')}")
        target_fn = self._run_custom_python_bot if bot.get("bot_type") == "custom_python" else self._run_bot_loop
        t_thread = threading.Thread(target=target_fn, args=(bot_id, runner), daemon=True)
        runner["thread"] = t_thread
        t_thread.start()
        if bot.get("bot_type") != "custom_python":
            bc_thread = threading.Thread(target=self._run_broadcast_scheduler, args=(bot_id, runner), daemon=True)
            runner["bc_thread"] = bc_thread
            bc_thread.start()
        run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('bot_started', name=bot.get('name'))))
        if self._is_ayugram_client():
            if self.get_setting('background_work_ayugram_notifications', False):
                run_on_ui_thread(self._sync_ayugram_notification, 120)
        elif self.get_setting('background_work_exteragram', False):
            if not getattr(self, "_bg_service_is_foreground", False):
                run_on_ui_thread(self._ensure_background_service_running, 120)
            else:
                run_on_ui_thread(self._refresh_background_service_notification, 120)
        elif self._is_exteragram_client() and not self._is_ayugram_client():
            run_on_ui_thread(self._show_background_work_prompt, 250)
        self._reload_ui()

    def _stop_bot(self, bot_id, silent=False):
        runner = self._runners.get(str(bot_id))
        if not runner:
            return
        runner["running"] = False
        try:
            runner["stop_event"].set()
        except Exception:
            pass
        try:
            child = runner.get("process")
            if child is not None and child.poll() is None:
                if runner.get("process_group") and hasattr(os, "killpg"):
                    try:
                        import signal
                        os.killpg(child.pid, signal.SIGTERM)
                    except Exception:
                        child.terminate()
                else:
                    child.terminate()
        except Exception:
            pass
        started = runner.get("started_at", 0)
        if started:
            elapsed = max(0, time.time() - started)
            self._update_bot(bot_id, lambda b: b.update({"total_active_sec": float(b.get("total_active_sec", 0)) + elapsed}))
        self._runners.pop(str(bot_id), None)
        bot = self._get_bot(bot_id)
        bname = bot.get("name") if bot else bot_id
        self._bot_log(bot_id, "INFO", f"Bot stopped: {bname}")
        if self._is_ayugram_client():
            run_on_ui_thread(self._sync_ayugram_notification, 120)
        elif self._has_running_bots():
            if self.get_setting('background_work_exteragram', False):
                run_on_ui_thread(self._refresh_background_service_notification, 120)
        else:
            run_on_ui_thread(lambda: (self._demote_background_service(self._bg_service_instance), self._cancel_background_notifications()), 120)
        if not silent:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('bot_stopped', name=bname)))
            self._reload_ui()

    def _restart_bot(self, bot_id):
        bid_s = str(bot_id)
        restarting = getattr(self, "_restarting_bots", None)
        if restarting is None:
            restarting = set()
            self._restarting_bots = restarting
        if bid_s in restarting:
            return
        restarting.add(bid_s)

        def _do_restart():
            try:
                bot = self._get_bot(bot_id)
                old_runner = self._runners.get(bid_s)
                self._stop_bot(bot_id, silent=True)
                if old_runner and old_runner.get("thread") is not None:
                    try:
                        old_runner["thread"].join(timeout=4.0)
                    except Exception:
                        pass
                time.sleep(0.15)
                self._start_bot(bot_id)
                if bot:
                    self._bot_log(bot_id, "INFO", f"Bot restarted: {bot.get('name')}")
                    run_on_ui_thread(lambda bname=bot.get('name'): BulletinHelper.show_info(self._t('bot_restarted', name=bname)))
            finally:
                restarting.discard(bid_s)
        threading.Thread(target=_do_restart, daemon=True).start()

    def _stop_all_bots(self):
        for bid in list(self._runners.keys()):
            self._stop_bot(bid, silent=True)
        try:
            self._demote_background_service(self._bg_service_instance)
        except Exception:
            pass
        self._cancel_background_notifications()

    def _tg_api_post(self, token, method, payload, timeout=35):
        clean_tok = self._sanitize_token(token)
        if not clean_tok or not re.match(r"^\d{5,15}:[A-Za-z0-9_-]{20,}$", clean_tok):
            raise ValueError("Invalid Telegram bot token")
        url = f"https://api.telegram.org/bot{clean_tok}/{method}"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json", "Connection": "close"},
            method="POST"
        )
        ctx = self._get_ssl_ctx()
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as he:
            err_body = ""
            try:
                err_body = he.read().decode("utf-8", "replace")
            except Exception:
                pass
            raise RuntimeError(f"HTTP {he.code} ({method}): {err_body or he.reason}")
        if not data.get("ok"):
            raise RuntimeError(data.get("description") or f"Telegram API error on {method}")
        return data.get("result")

    def _build_markups(self, buttons_cfg):
        if not buttons_cfg:
            return None, None
        inline_rows = []
        reply_rows = []
        color_style_map = {"green": "success", "red": "danger", "accent": "primary"}
        for b in buttons_cfg:
            b_text = str(b.get("text") or "Button")
            b_type = b.get("type", "inline")
            sub = b.get("sub_action", "none" if b_type == "reply" else "callback")
            val = str(b.get("value") or "")
            same_row = bool(b.get("same_row", False))
            style = color_style_map.get(b.get("color", "default"))
            if b_type == "inline":
                if sub == "url":
                    btn = {"text": b_text, "url": val or "https://t.me"}
                elif sub == "webapp":
                    btn = {"text": b_text, "web_app": {"url": val or "https://t.me"}}
                elif sub == "copy":
                    btn = {"text": b_text, "copy_text": {"text": val or b_text}}
                else:
                    btn = {"text": b_text, "callback_data": (val or b_text)[:64]}
                eid = str(b.get("emoji_id") or "").strip()
                if eid:
                    btn["icon_custom_emoji_id"] = eid
                if style:
                    btn["style"] = style
                if same_row and inline_rows:
                    inline_rows[-1].append(btn)
                else:
                    inline_rows.append([btn])
            elif b_type == "reply":
                btn = {"text": b_text}
                if sub == "contact":
                    btn["request_contact"] = True
                eid = str(b.get("emoji_id") or "").strip()
                if eid:
                    btn["icon_custom_emoji_id"] = eid
                if style:
                    btn["style"] = style
                if same_row and reply_rows:
                    reply_rows[-1].append(btn)
                else:
                    reply_rows.append([btn])
        in_mk = {"inline_keyboard": inline_rows} if inline_rows else None
        rp_mk = {"keyboard": reply_rows, "resize_keyboard": True} if reply_rows else None
        return in_mk, rp_mk

    def _build_in_message_buttons_html(self, buttons_cfg):
        if not buttons_cfg:
            return ""
        color_style_map = {"green": "success", "red": "danger", "accent": "primary"}
        rows = []
        for b in buttons_cfg:
            if b.get("type", "inline") != "in_message":
                continue
            b_text = _html.escape(str(b.get("text") or "Button"))
            sub = b.get("sub_action", "callback")
            val = _html.escape(str(b.get("value") or ""), quote=True)
            style = color_style_map.get(b.get("color", "default"))
            attrs = []
            if sub == "url":
                attrs.append('type="url"')
                attrs.append(f'url="{val or "https://t.me"}"')
            elif sub == "webapp":
                attrs.append('type="web_app"')
                attrs.append(f'url="{val or "https://t.me"}"')
            elif sub == "copy":
                attrs.append('type="copy_text"')
                attrs.append(f'text="{val or b_text}"')
            else:
                attrs.append('type="callback_data"')
                cb_d = _html.escape(str(b.get("value") or b.get("text") or "btn")[:64], quote=True)
                attrs.append(f'data="{cb_d}"')
            if style:
                attrs.append(f'style="{style}"')
            eid = str(b.get("emoji_id") or "").strip()
            epref = f'<tg-emoji emoji-id="{_html.escape(eid, quote=True)}"></tg-emoji> ' if eid else ""
            tag = f"<tg-button {' '.join(attrs)}>{epref}{b_text}</tg-button>"
            if bool(b.get("same_row", False)) and rows:
                rows[-1].append(tag)
            else:
                rows.append([tag])
        if not rows:
            return ""
        return "".join(f"<tg-button-row>{''.join(r)}</tg-button-row>" for r in rows)

    def _build_markup(self, buttons_cfg):
        in_mk, rp_mk = self._build_markups(buttons_cfg)
        return in_mk or rp_mk

    def _strip_markup_styles(self, markup):
        out = dict(markup)
        for key in ("inline_keyboard", "keyboard"):
            if key in out:
                new_rows = []
                for row in out[key]:
                    new_rows.append([{k: v for k, v in btn.items() if k not in ("style", "icon_custom_emoji_id")} for btn in row])
                out[key] = new_rows
        return out

    def _tg_api_media_group(self, token, chat_id, media_type, file_paths, caption="", timeout=45, media_items=None, reply_to=None):
        boundary = f"----BotBuilderMG{uuid.uuid4().hex}"
        chunks = []
        if media_items is None:
            media_items = []
            for idx, fp in enumerate(file_paths):
                att_name = f"file{idx}"
                item = {"type": media_type, "media": f"attach://{att_name}"}
                if idx == 0 and caption:
                    item["caption"] = str(caption)
                media_items.append(item)
        fields = {"chat_id": str(chat_id), "media": json.dumps(media_items, ensure_ascii=False)}
        if reply_to is not None:
            fields["reply_to_message_id"] = str(int(reply_to))
        for k, v in fields.items():
            chunks.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
        for idx, fp in enumerate(file_paths):
            fname = os.path.basename(fp) or f"file_{idx}"
            with open(fp, "rb") as f:
                data_bytes = f.read()
            chunks.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file{idx}\"; filename=\"{fname}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode("utf-8"))
            chunks.append(data_bytes)
            chunks.append(b"\r\n")
        chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(chunks)
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{self._sanitize_token(token)}/sendMediaGroup",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Connection": "close"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=timeout, context=self._get_ssl_ctx()) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        if not res.get("ok"):
            raise Exception(res.get("description", "Telegram API error"))
        return res.get("result")

    def _tg_api_multipart(self, token, method, fields, file_field, file_path, timeout=45):
        import http.client
        boundary = f"----BotBuilder{uuid.uuid4().hex}"
        prefix_parts = []
        for k, v in fields.items():
            if v is None:
                continue
            prefix_parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
        fname = os.path.basename(file_path)
        _ext = os.path.splitext(fname)[1].lower()
        _ctype = {
            ".webp": "image/webp",
            ".tgs": "application/x-tgsticker",
            ".webm": "video/webm",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".mp4": "video/mp4",
            ".mov": "video/quicktime",
            ".ogg": "audio/ogg",
            ".oga": "audio/ogg",
            ".mp3": "audio/mpeg",
            ".m4a": "audio/mp4",
            ".flac": "audio/flac",
            ".wav": "audio/wav",
            ".pdf": "application/pdf",
        }.get(_ext, "application/octet-stream")
        file_hdr = f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{fname}\"\r\nContent-Type: {_ctype}\r\n\r\n".encode("utf-8")
        prefix_parts.append(file_hdr)
        prefix = b"".join(prefix_parts)
        suffix = f"\r\n--{boundary}--\r\n".encode("utf-8")
        file_size = int(os.path.getsize(file_path))
        total_len = len(prefix) + file_size + len(suffix)
        conn = http.client.HTTPSConnection("api.telegram.org", timeout=timeout, context=self._get_ssl_ctx())
        try:
            conn.putrequest("POST", f"/bot{token}/{method}")
            conn.putheader("Content-Type", f"multipart/form-data; boundary={boundary}")
            conn.putheader("Content-Length", str(total_len))
            conn.putheader("Connection", "close")
            conn.endheaders()
            conn.send(prefix)
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(131072)
                    if not chunk:
                        break
                    conn.send(chunk)
            conn.send(suffix)
            resp = conn.getresponse()
            raw_body = resp.read().decode("utf-8", errors="replace")
            if resp.status >= 400:
                raise RuntimeError(f"HTTP {resp.status} ({method}): {raw_body or resp.reason}")
            data = json.loads(raw_body)
        finally:
            try:
                conn.close()
            except Exception:
                pass
        if not data.get("ok"):
            raise RuntimeError(data.get("description") or f"Telegram API error on {method}")
        return data.get("result")

    def _compose_rich_html(self, handler, plain_text, user):
        src_html = self._render_placeholders_dict((handler or {}).get("source") or "", user).strip() if user else str((handler or {}).get("source") or "").strip()
        in_msg_btns = self._build_in_message_buttons_html((handler or {}).get("buttons"))
        if not src_html and not in_msg_btns:
            return ""
        base_html = src_html if src_html else f"<p>{_html.escape(str(plain_text or '...'))}</p>"
        return base_html + in_msg_btns

    def _send_bot_message(self, token, chat_id, text, markup=None, handler=None, user=None):
        in_mk, rp_mk = self._build_markups((handler or {}).get("buttons")) if handler else (markup, None)
        primary_mk = in_mk or rp_mk or markup
        rich_html = self._compose_rich_html(handler, text, user)
        if rich_html:
            clean_rhtml = re.sub(r"</?html[^>]*>|</?body[^>]*>", "", rich_html, flags=re.IGNORECASE).strip()
            rm_payload = {"chat_id": chat_id, "rich_message": {"html": clean_rhtml}}
            if primary_mk is not None:
                rm_payload["reply_markup"] = primary_mk
            try:
                return self._tg_api_post(token, "sendRichMessage", rm_payload)
            except Exception as re_err:
                pass
                if primary_mk is not None:
                    try:
                        rm_payload["reply_markup"] = self._strip_markup_styles(primary_mk)
                        return self._tg_api_post(token, "sendRichMessage", rm_payload)
                    except Exception:
                        pass
        safe_text = str(text or "").strip() and str(text) or "..."
        photos = [p for p in ((handler or {}).get("rich_photos") or []) if os.path.exists(p)]
        docs = [d for d in ((handler or {}).get("rich_documents") or []) if os.path.exists(d)]
        if photos:
            cap = safe_text if safe_text != "..." else ""
            if len(photos) == 1:
                fields = {"chat_id": str(chat_id), "caption": cap}
                if primary_mk is not None:
                    fields["reply_markup"] = json.dumps(primary_mk, ensure_ascii=False)
                return self._tg_api_multipart(token, "sendPhoto", fields, "photo", photos[0])
            res = self._tg_api_media_group(token, chat_id, "photo", photos[:10], caption=cap)
            if primary_mk is not None:
                try:
                    self._tg_api_post(token, "sendMessage", {"chat_id": chat_id, "text": "⁣", "reply_markup": primary_mk})
                except Exception:
                    pass
            return res
        if docs:
            cap = safe_text if safe_text != "..." else ""
            if len(docs) == 1:
                fields = {"chat_id": str(chat_id), "caption": cap}
                if primary_mk is not None:
                    fields["reply_markup"] = json.dumps(primary_mk, ensure_ascii=False)
                return self._tg_api_multipart(token, "sendDocument", fields, "document", docs[0])
            res = self._tg_api_media_group(token, chat_id, "document", docs[:10], caption=cap)
            if primary_mk is not None:
                try:
                    self._tg_api_post(token, "sendMessage", {"chat_id": chat_id, "text": "⁣", "reply_markup": primary_mk})
                except Exception:
                    pass
            return res
        if rich_html and not photos and not docs:
            html_msg = re.sub(r"</p>\s*<p[^>]*>", "\n\n", re.sub(r"</?html[^>]*>|</?body[^>]*>", "", rich_html, flags=re.IGNORECASE))
            html_msg = re.sub(r"</?p[^>]*>", "", html_msg).strip()
            if html_msg:
                hp = {"chat_id": chat_id, "text": html_msg, "parse_mode": "HTML"}
                if primary_mk is not None:
                    hp["reply_markup"] = primary_mk
                try:
                    return self._tg_api_post(token, "sendMessage", hp)
                except Exception:
                    pass
        payload = {"chat_id": chat_id, "text": safe_text}
        if primary_mk is not None:
            payload["reply_markup"] = primary_mk
        try:
            return self._tg_api_post(token, "sendMessage", payload)
        except Exception as e:
            if primary_mk is not None and "style" in json.dumps(primary_mk):
                payload["reply_markup"] = self._strip_markup_styles(primary_mk)
                return self._tg_api_post(token, "sendMessage", payload)
            raise e

    def _record_bot_sent_chat_message(self, bot_id, chat_id, resp, sr, msg_src=None):
        if not hasattr(self, "_append_chat_message"):
            return
        first_sr = sr[0] if isinstance(sr, list) and sr and isinstance(sr[0], dict) else sr
        mid = first_sr.get("message_id") if isinstance(first_sr, dict) else None
        handler = msg_src or {}
        photos = [p for p in (handler.get("rich_photos") or []) if p and os.path.exists(p)]
        docs = [d for d in (handler.get("rich_documents") or []) if d and os.path.exists(d)]
        if photos:
            gid = (int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF) if len(photos) > 1 else None
            self._append_chat_message(bot_id, chat_id, "out", resp, msg_id=mid, media_type="photo", media_path=photos[0], grouped_id=gid)
            for extra_i, extra_p in enumerate(photos[1:], start=1):
                extra_mid = None
                if isinstance(sr, list) and extra_i < len(sr) and isinstance(sr[extra_i], dict):
                    extra_mid = sr[extra_i].get("message_id")
                self._append_chat_message(bot_id, chat_id, "out", "", msg_id=extra_mid, media_type="photo", media_path=extra_p, grouped_id=gid)
            return
        if docs:
            gid = (int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF) if len(docs) > 1 else None
            self._append_chat_message(bot_id, chat_id, "out", resp, msg_id=mid, media_type="document", media_path=docs[0], grouped_id=gid)
            for extra_i, extra_d in enumerate(docs[1:], start=1):
                extra_mid = None
                if isinstance(sr, list) and extra_i < len(sr) and isinstance(sr[extra_i], dict):
                    extra_mid = sr[extra_i].get("message_id")
                self._append_chat_message(bot_id, chat_id, "out", "", msg_id=extra_mid, media_type="document", media_path=extra_d, grouped_id=gid)
            return
        self._append_chat_message(bot_id, chat_id, "out", resp, msg_id=mid)

    def _edit_bot_message(self, token, chat_id, message_id, text, markup=None, handler=None, user=None):
        photos = [p for p in ((handler or {}).get("rich_photos") or []) if os.path.exists(p)]
        docs = [d for d in ((handler or {}).get("rich_documents") or []) if os.path.exists(d)]
        if photos or docs:
            try:
                self._tg_api_post(token, "deleteMessage", {"chat_id": chat_id, "message_id": message_id}, timeout=15)
            except Exception:
                pass
            return self._send_bot_message(token, chat_id, text, markup, handler=handler, user=user)
        in_mk, _ = self._build_markups((handler or {}).get("buttons")) if handler else (markup, None)
        primary_mk = in_mk or markup
        rich_html = self._compose_rich_html(handler, text, user)
        if rich_html:
            payload = {"chat_id": chat_id, "message_id": message_id, "rich_message": {"html": rich_html}}
            if primary_mk is not None:
                payload["reply_markup"] = primary_mk
            try:
                return self._tg_api_post(token, "editMessageText", payload)
            except Exception:
                pass
        safe_text = str(text or "").strip() and str(text) or "..."
        payload = {"chat_id": chat_id, "message_id": message_id, "text": safe_text}
        if primary_mk is not None:
            payload["reply_markup"] = primary_mk
        try:
            return self._tg_api_post(token, "editMessageText", payload)
        except Exception as e:
            if primary_mk is not None and "style" in json.dumps(primary_mk):
                payload["reply_markup"] = self._strip_markup_styles(primary_mk)
                return self._tg_api_post(token, "editMessageText", payload)
            raise e

    def _fetch_user_avatar_worker(self, bot_id, token, uid):
        try:
            photos = self._tg_api_get(token, f"getUserProfilePhotos?user_id={uid}&limit=1")
            items = photos.get("photos") or []
            if not items or not items[0]:
                return
            file_id = items[0][-1].get("file_id")
            if not file_id:
                return
            finfo = self._tg_api_get(token, f"getFile?file_id={file_id}")
            fpath = finfo.get("file_path")
            if not fpath:
                return
            dl_url = f"https://api.telegram.org/file/bot{token}/{fpath}"
            udir = os.path.join(self._get_bot_dir(bot_id), "user_avatars")
            os.makedirs(udir, exist_ok=True)
            out_file = os.path.join(udir, f"{uid}.jpg")
            with urllib.request.urlopen(dl_url, timeout=15) as resp:
                with open(out_file, "wb") as out:
                    out.write(resp.read())
            def _save_av(b):
                u = (b.get("users") or {}).get(str(uid))
                if u is not None:
                    u["avatar_path"] = out_file
            self._update_bot(bot_id, _save_av)
        except Exception:
            pass

    def _record_user_stat(self, bot_id, user_dict, is_click=False, is_command=False):
        if not isinstance(user_dict, dict):
            return
        need_av = [False]
        uid_s = str(user_dict.get("id", ""))
        def _upd(b):
            users = b.setdefault("users", {})
            if not uid_s:
                return
            full_name = f"{user_dict.get('first_name', '') or ''} {user_dict.get('last_name', '') or ''}".strip()
            u = users.setdefault(uid_s, {
                "id": uid_s,
                "username": str(user_dict.get("username", "") or ""),
                "name": full_name,
                "clicks": 0,
                "commands": 0,
            })
            u["username"] = str(user_dict.get("username", "") or "")
            u["name"] = full_name
            if is_click:
                u["clicks"] = int(u.get("clicks", 0)) + 1
            if is_command:
                u["commands"] = int(u.get("commands", 0)) + 1
            if not u.get("avatar_path") or not os.path.exists(str(u.get("avatar_path"))):
                need_av[0] = True
        bot = self._update_bot(bot_id, _upd)
        if need_av[0] and bot and uid_s:
            tok = bot.get("token") or ""
            if tok:
                threading.Thread(target=self._fetch_user_avatar_worker, args=(bot_id, tok, uid_s), daemon=True).start()

    def _get_handler_message_ids(self, handler):
        if not isinstance(handler, dict):
            return []
        mids = [str(x) for x in (handler.get("message_ids") or []) if str(x).strip()]
        if mids:
            return mids
        mid = str(handler.get("message_id") or "").strip()
        return [mid] if mid else []

    def _confirm_detach_trigger_message(self, bot_id, h_type, h_id, m_idx, m_title):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('detach_message'))
        builder.set_message(self._t('detach_message_confirm', name=m_title))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                for h in (b.get("handlers") or {}).get(h_type, []):
                    if str(h.get("id")) == str(h_id):
                        cur = self._get_handler_message_ids(h)
                        if 0 <= m_idx < len(cur):
                            cur.pop(m_idx)
                        h["message_ids"] = cur
                        h["message_id"] = cur[0] if cur else ""
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _create_new_message(self, bot_id):
        bot = self._get_bot(bot_id)
        existing = (bot.get("messages") or []) if bot else []
        if existing:
            lm = existing[-1]
            if (
                not str(lm.get("text") or "").strip()
                and not (lm.get("rich_photos") or [])
                and not (lm.get("rich_documents") or [])
                and not (lm.get("buttons") or [])
            ):
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                return
        used_names = {str(m.get("name") or "") for m in existing}
        n = 1
        while self._t('default_message_name', n=n) in used_names or t('default_message_name', lang='ru', n=n) in used_names:
            n += 1
        new_name = self._t('default_message_name', n=n)
        mid = uuid.uuid4().hex[:8]
        def _upd(b):
            ms = b.setdefault("messages", [])
            ms.append({
                "id": mid,
                "name": new_name,
                "text": "",
                "source": "",
                "rich_photos": [],
                "rich_documents": [],
                "buttons": [],
            })
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _confirm_delete_message(self, bot_id, msg_id, msg_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_message'))
        builder.set_message(self._t('delete_message_confirm', name=msg_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            snap = [None]
            def _upd(b):
                ms = b.get("messages") or []
                for i, m in enumerate(ms):
                    if str(m.get("id")) == str(msg_id):
                        snap[0] = (i, dict(m))
                        break
                b["messages"] = [m for m in ms if str(m.get("id")) != str(msg_id)]
                for hlist in (b.get("handlers") or {}).values():
                    if isinstance(hlist, list):
                        for h in hlist:
                            if isinstance(h, dict):
                                cur_mids = self._get_handler_message_ids(h)
                                if str(msg_id) in cur_mids:
                                    cur_mids = [x for x in cur_mids if x != str(msg_id)]
                                    h["message_ids"] = cur_mids
                                    h["message_id"] = cur_mids[0] if cur_mids else ""
                                elif str(h.get("message_id") or "") == str(msg_id):
                                    h["message_id"] = ""
            self._update_bot(bot_id, _upd)
            self._reload_ui()
            if snap[0] is not None:
                idx_old, old_m = snap[0]
                def on_undo():
                    def _rest(b):
                        ml = b.setdefault("messages", [])
                        ml.insert(max(0, min(idx_old, len(ml))), old_m)
                    self._update_bot(bot_id, _rest)
                    self._reload_ui()
                run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('message_deleted'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _update_message_field(self, bot_id, msg_id, field, value):
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    m[field] = value
                    break
        self._update_bot(bot_id, _upd)

    def _create_attachment_chip_row(self, context, label, on_remove):
        dp = AndroidUtilities.dp
        row = LinearLayout(context)
        row.setOrientation(LinearLayout.HORIZONTAL)
        row.setGravity(Gravity.CENTER_VERTICAL)
        row.setPadding(dp(10), dp(6), dp(10), dp(6))
        try:
            rbg = GradientDrawable()
            rbg.setShape(GradientDrawable.RECTANGLE)
            rbg.setCornerRadius(dp(12))
            rbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            row.setBackground(rbg)
        except Exception:
            pass
        tv = TextView(context)
        tv.setText(str(label))
        tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13)
        tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        tv.setSingleLine(True)
        tv.setEllipsize(TextUtils.TruncateAt.MIDDLE)
        row.addView(tv, LayoutHelper.createLinear(0, -2, 1.0))
        del_tv = TextView(context)
        del_tv.setText("✕")
        del_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        del_tv.setPadding(dp(8), 0, dp(2), 0)
        del_tv.setTextColor(Theme.getColor(Theme.key_text_RedRegular))
        del_tv.setOnClickListener(OnClickListener(lambda v: on_remove()))
        row.addView(del_tv, LayoutHelper.createLinear(-2, -2))
        return row

    def _confirm_remove_message_attachment(self, bot_id, msg_id, is_photo, idx, fname):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('remove_media_title'))
        builder.set_message(self._t('remove_media_confirm', name=fname))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._remove_message_attachment(bot_id, msg_id, is_photo, idx)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _remove_message_attachment(self, bot_id, msg_id, is_photo, idx):
        removed = [None]
        key = "rich_photos" if is_photo else "rich_documents"
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    arr = m.get(key) or []
                    if 0 <= idx < len(arr):
                        removed[0] = arr.pop(idx)
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()
        if removed[0] is not None:
            def on_undo():
                def _rest(b):
                    for m in (b.get("messages") or []):
                        if str(m.get("id")) == str(msg_id):
                            arr = m.setdefault(key, [])
                            arr.insert(max(0, min(idx, len(arr))), removed[0])
                            break
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('attachment_deleted'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))

    def _open_photo_picker_for_message(self, bot_id, msg_id):
        try:
            frag = get_last_fragment()
            PA = find_class("org.telegram.ui.PhotoAlbumPickerActivity")
            PADel = find_class("org.telegram.ui.PhotoAlbumPickerActivity$PhotoAlbumPickerActivityDelegate")
            if frag and PA is not None and PADel is not None:
                picker = PA(jint(0), False, False, None)
                class _PDel(dynamic_proxy(PADel)):
                    def didSelectPhotos(self_d, photos, notify, scheduleDate):
                        paths = []
                        try:
                            for i in range(int(photos.size())):
                                item = photos.get(i)
                                p = getattr(item, "path", None)
                                if p:
                                    paths.append(str(p))
                        except Exception:
                            pass
                        if paths:
                            def _upd(b):
                                for m in (b.get("messages") or []):
                                    if str(m.get("id")) == str(msg_id):
                                        m.setdefault("rich_photos", []).extend(paths)
                                        break
                            self._update_bot(bot_id, _upd)
                            self._reload_ui()
                    def startPhotoSelectActivity(self_d):
                        pass
                picker.setDelegate(_PDel())
                frag.presentFragment(picker)
                return
        except Exception as e:
            pass
        run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('pick_file_error')))

    def _open_doc_picker_for_message(self, bot_id, msg_id):
        try:
            frag = get_last_fragment()
            DSA = find_class("org.telegram.ui.Components.DocumentSelectActivity") or find_class("org.telegram.ui.DocumentSelectActivity")
            DSADel = find_class("org.telegram.ui.Components.DocumentSelectActivity$DocumentSelectActivityDelegate") or find_class("org.telegram.ui.DocumentSelectActivity$DocumentSelectActivityDelegate")
            if frag and DSA is not None and DSADel is not None:
                picker = DSA(False)
                class _DDel(dynamic_proxy(DSADel)):
                    def didSelectFiles(self_d, activity, files, caption, notify, scheduleDate):
                        paths = []
                        try:
                            for i in range(int(files.size())):
                                p = files.get(i)
                                if p:
                                    paths.append(str(p))
                        except Exception:
                            pass
                        if paths:
                            def _upd(b):
                                for m in (b.get("messages") or []):
                                    if str(m.get("id")) == str(msg_id):
                                        m.setdefault("rich_documents", []).extend(paths)
                                        break
                            self._update_bot(bot_id, _upd)
                            self._reload_ui()
                    def startDocumentSelectActivity(self_d):
                        pass
                picker.setDelegate(_DDel())
                frag.presentFragment(picker)
                return
        except Exception as e:
            pass
        run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('pick_file_error')))

    def _add_message_button(self, bot_id, msg_id):
        bot = self._get_bot(bot_id)
        if bot:
            for m in (bot.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    btns = m.get("buttons") or []
                    if btns:
                        lb = btns[-1]
                        is_def = (
                            str(lb.get("text") or "") in (t('default_button_text', lang='ru'), t('default_button_text', lang='en'), "")
                            and lb.get("type", "inline") == "inline"
                            and str(lb.get("value") or "") == ""
                            and lb.get("color", "default") == "default"
                            and not bool(lb.get("same_row", False))
                        )
                        if is_def:
                            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                            return
                    break
        default_button_text = self._t('default_button_text')
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    m.setdefault("buttons", []).append({
                        "text": default_button_text,
                        "type": "inline",
                        "value": "",
                        "color": "default",
                        "same_row": False,
                    })
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _update_msg_button_field(self, bot_id, msg_id, idx, field, value):
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    btns = m.get("buttons") or []
                    if 0 <= idx < len(btns):
                        btns[idx][field] = value
                    break
        self._update_bot(bot_id, _upd)

    def _update_msg_button_type(self, bot_id, msg_id, idx, val):
        types = ["inline", "reply", "in_message"]
        new_type = types[int(val)] if 0 <= int(val) < len(types) else "inline"
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    btns = m.get("buttons") or []
                    if 0 <= idx < len(btns):
                        btns[idx]["type"] = new_type
                        btns[idx]["sub_action"] = "none" if new_type == "reply" else "callback"
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _update_msg_button_sub(self, bot_id, msg_id, idx, sub_val):
        self._update_msg_button_field(bot_id, msg_id, idx, "sub_action", sub_val)
        self._reload_ui()

    def _confirm_delete_msg_button(self, bot_id, msg_id, idx):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_button'))
        builder.set_message(self._t('delete_button_confirm', n=idx + 1))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_msg_button(bot_id, msg_id, idx)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _delete_msg_button(self, bot_id, msg_id, idx):
        removed = [None]
        def _upd(b):
            for m in (b.get("messages") or []):
                if str(m.get("id")) == str(msg_id):
                    btns = m.get("buttons") or []
                    if 0 <= idx < len(btns):
                        removed[0] = dict(btns.pop(idx))
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()
        if removed[0] is not None:
            def on_undo():
                def _rest(b):
                    for m in (b.get("messages") or []):
                        if str(m.get("id")) == str(msg_id):
                            btns = m.setdefault("buttons", [])
                            btns.insert(max(0, min(idx, len(btns))), removed[0])
                            break
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('button_deleted', n=idx + 1), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))

    def _resolve_handler_message(self, bot_cfg, handler):
        mid = str((handler or {}).get("message_id") or "")
        if mid and bot_cfg:
            for m in (bot_cfg.get("messages") or []):
                if str(m.get("id")) == mid:
                    return m
        return handler

    def _get_step_list_by_path(self, fn_obj, path=None):
        steps = fn_obj.setdefault("steps", [])
        if not path:
            return steps
        cur = steps
        for idx, branch in path:
            if not (0 <= idx < len(cur)):
                return None
            key = "then_steps" if branch == "then" else "else_steps"
            cur = cur[idx].setdefault(key, [])
        return cur

    def _step_type_title(self, stype):
        mapping = {
            "send_to_user": "step_send_to_user",
            "forward_to_id": "step_forward_to_id",
            "notify_id": "step_notify_id",
            "add_state": "step_add_state",
            "remove_state": "step_remove_state",
            "set_var": "step_set_var",
            "delete_var": "step_delete_var",
            "set_cell": "step_set_cell",
            "delete_cell": "step_delete_cell",
            "if_else": "step_if_else",
            "write_log": "step_write_log",
            "block_user": "step_block_user",
            "delay": "step_delay",
            "python_code": "step_python_code",
        }
        return self._t(mapping.get(stype, "step_n"))

    def _create_new_function(self, bot_id):
        bot = self._get_bot(bot_id)
        existing = (bot.get("functions") or []) if bot else []
        if existing:
            lf = existing[-1]
            if not (lf.get("steps") or []):
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                return
        used_names = {str(f.get("name") or "") for f in existing}
        n = 1
        while self._t('default_handler_name', n=n) in used_names or t('default_handler_name', lang='ru', n=n) in used_names:
            n += 1
        new_name = self._t('default_handler_name', n=n)
        fid = uuid.uuid4().hex[:8]
        def _upd(b):
            fns = b.setdefault("functions", [])
            fns.append({
                "id": fid,
                "name": new_name,
                "steps": [],
            })
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"Created function {fid}")
        self._reload_ui()

    def _confirm_delete_function(self, bot_id, fn_id, fn_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_processor'))
        builder.set_message(self._t('delete_processor_confirm', name=fn_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            snap = [None]
            def _upd(b):
                fns = b.get("functions") or []
                for i, f in enumerate(fns):
                    if str(f.get("id")) == str(fn_id):
                        snap[0] = (i, dict(f))
                        break
                b["functions"] = [f for f in fns if str(f.get("id")) != str(fn_id)]
                for hlist in (b.get("handlers") or {}).values():
                    if isinstance(hlist, list):
                        for h in hlist:
                            if isinstance(h, dict) and "functions" in h:
                                h["functions"] = [x for x in (h.get("functions") or []) if str(x) != str(fn_id)]
            self._update_bot(bot_id, _upd)
            self._reload_ui()
            if snap[0] is not None:
                idx_old, old_fn = snap[0]
                def on_undo():
                    def _rest(b):
                        fl = b.setdefault("functions", [])
                        fl.insert(max(0, min(idx_old, len(fl))), old_fn)
                    self._update_bot(bot_id, _rest)
                    self._reload_ui()
                run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('processor_deleted'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _parse_float_safe(self, val, default=0.0):
        try:
            return float(str(val).replace(",", ".").strip())
        except Exception:
            return default

    def _update_function_name(self, bot_id, fn_id, val):
        def _upd(b):
            for f in (b.get("functions") or []):
                if str(f.get("id")) == str(fn_id):
                    f["name"] = str(val or "")
                    break
        self._update_bot(bot_id, _upd)

    def _update_step_field(self, bot_id, fn_id, path, idx, field, val):
        def _upd(b):
            for f in (b.get("functions") or []):
                if str(f.get("id")) == str(fn_id):
                    st_list = self._get_step_list_by_path(f, path)
                    if st_list is not None and 0 <= idx < len(st_list):
                        st_list[idx][field] = val
                    break
        self._update_bot(bot_id, _upd)

    def _update_step_field_reload(self, bot_id, fn_id, path, idx, field, val):
        self._update_step_field(bot_id, fn_id, path, idx, field, val)
        self._reload_ui()

    def _compute_cell_value(self, old_val, step, rendered_val):
        mode = str(step.get("mode") or "replace")
        if mode != "append":
            return rendered_val
        append_type = str(step.get("append_type") or "text")
        if append_type == "number":
            op = str(step.get("math_op") or "add")
            def _to_num(x):
                s = str(x if x is not None else "").strip().replace(",", ".")
                if not s:
                    return 0.0
                return float(s)
            try:
                a = _to_num(old_val)
                b = _to_num(rendered_val)
                if op == "add":
                    res = a + b
                elif op == "sub":
                    res = a - b
                elif op == "mul":
                    res = a * b
                elif op == "div":
                    res = a / b if b != 0 else a
                elif op == "pow":
                    res = a ** b
                elif op == "mod":
                    res = a % b if b != 0 else a
                elif op == "floordiv":
                    res = a // b if b != 0 else a
                else:
                    res = a + b
                if isinstance(res, float) and res.is_integer():
                    return str(int(res))
                return str(res)
            except Exception:
                return str(old_val if old_val is not None else "")
        else:
            old_s = str(old_val if old_val is not None else "")
            if not old_s:
                return str(rendered_val or "")
            raw_sep = step.get("separator")
            if raw_sep is None:
                raw_sep = "\\n"
            sep = str(raw_sep).replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "\r")
            return f"{old_s}{sep}{rendered_val}"

    def _update_step_cond_type(self, bot_id, fn_id, path, idx, new_ct):
        self._update_step_field(bot_id, fn_id, path, idx, "cond_type", new_ct)
        self._reload_ui()

    def _update_var_ttl_preset(self, bot_id, fn_id, path, idx, sel_idx, presets):
        def _upd(b):
            for f in (b.get("functions") or []):
                if str(f.get("id")) == str(fn_id):
                    st_list = self._get_step_list_by_path(f, path)
                    if st_list is not None and 0 <= idx < len(st_list):
                        if 0 <= sel_idx < len(presets):
                            st_list[idx]["ttl_hours"] = presets[sel_idx]
                            st_list[idx]["custom_ttl"] = False
                        else:
                            st_list[idx]["custom_ttl"] = True
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _move_step(self, bot_id, fn_id, path, idx, delta):
        def _upd(b):
            for f in (b.get("functions") or []):
                if str(f.get("id")) == str(fn_id):
                    st_list = self._get_step_list_by_path(f, path)
                    new_idx = idx + delta
                    if st_list is not None and 0 <= idx < len(st_list) and 0 <= new_idx < len(st_list):
                        st_list[idx], st_list[new_idx] = st_list[new_idx], st_list[idx]
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _confirm_delete_step(self, bot_id, fn_id, path, idx):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_step'))
        builder.set_message(self._t('delete_step_confirm', n=idx + 1))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_step(bot_id, fn_id, path, idx)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _delete_step(self, bot_id, fn_id, path, idx):
        removed = [None]
        def _upd(b):
            for f in (b.get("functions") or []):
                if str(f.get("id")) == str(fn_id):
                    st_list = self._get_step_list_by_path(f, path)
                    if st_list is not None and 0 <= idx < len(st_list):
                        removed[0] = dict(st_list.pop(idx))
                    break
        self._update_bot(bot_id, _upd)
        self._reload_ui()
        if removed[0] is not None:
            def on_undo():
                def _rest(b):
                    for f in (b.get("functions") or []):
                        if str(f.get("id")) == str(fn_id):
                            st_list = self._get_step_list_by_path(f, path)
                            if st_list is not None:
                                st_list.insert(max(0, min(idx, len(st_list))), removed[0])
                            break
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('step_deleted'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))

    def _step_type_icon(self, stype):
        return {
            "send_to_user": "msg_send",
            "forward_to_id": "msg_forward",
            "notify_id": "msg_channel",
            "if_else": "msg_replace",
            "add_state": "msg_add",
            "remove_state": "msg_delete",
            "set_var": "msg_edit",
            "delete_var": "msg_archive",
            "set_cell": "msg_list",
            "delete_cell": "msg_unarchive",
            "write_log": "msg_info",
            "block_user": "msg_block",
            "delay": "msg_calendar",
            "python_code": "msg_bot",
        }.get(str(stype or ""), "msg_settings")

    def _edit_step_multiline(self, bot_id, fn_id, path, idx, field, title, hint=""):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        cur_val = ""
        for f in (bot.get("functions") or []):
            if str(f.get("id")) == str(fn_id):
                st_list = self._get_step_list_by_path(f, path)
                if st_list is not None and 0 <= idx < len(st_list):
                    cur_val = str(st_list[idx].get(field) or "")
                break
        def _on_save(val):
            self._update_step_field(bot_id, fn_id, path, idx, field, val)
            self._reload_ui()
        self._show_custom_code_editor_sheet(title, cur_val, _on_save, hint=hint)

    def _confirm_detach_processor(self, bot_id, h_type, h_id, f_idx, fn_title):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('detach_processor'))
        builder.set_message(self._t('detach_processor_confirm', name=fn_title))
        def on_yes(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            removed = [None]
            def _upd(b):
                for h in (b.get("handlers") or {}).get(h_type, []):
                    if str(h.get("id")) == str(h_id):
                        fl = h.setdefault("functions", [])
                        if 0 <= f_idx < len(fl):
                            removed[0] = fl.pop(f_idx)
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
            if removed[0] is not None:
                def on_undo():
                    def _rest(b):
                        for h in (b.get("handlers") or {}).get(h_type, []):
                            if str(h.get("id")) == str(h_id):
                                fl = h.setdefault("functions", [])
                                fl.insert(max(0, min(f_idx, len(fl))), removed[0])
                                break
                    self._update_bot(bot_id, _rest)
                    self._reload_ui()
                run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('processor_detached'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))
        builder.set_positive_button(self._t('detach_btn'), on_yes)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _pick_attach_function(self, bot_id, h_type, h_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        fns = bot.get("functions") or []
        if not fns:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_processors_to_attach')))
            return
        opts = [(str(f.get("name") or f.get("id")), f"{len(f.get('steps') or [])}") for f in fns]
        def _on_sel(which):
            fid = str(fns[which].get("id"))
            def _upd(b):
                for h in (b.get("handlers") or {}).get(h_type, []):
                    if str(h.get("id")) == str(h_id):
                        h.setdefault("functions", []).append(fid)
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        self._show_templates_action_sheet(self._t('attach_processor'), opts, _on_sel)

    def _format_var_ttl_label(self, ttl_hours):
        try:
            h = float(ttl_hours or 0)
        except Exception:
            h = 0.0
        if h <= 0:
            return self._t('ttl_never')
        h_s = str(int(h)) if h.is_integer() else str(h)
        return self._t('ttl_hours_short', h=h_s)

    def _get_bot_vars_list(self, bot):
        out = []
        seen = set()
        for item in (bot.get("bot_vars") or []):
            if isinstance(item, dict):
                nm = str(item.get("name") or "").strip()
                if nm and nm not in seen:
                    seen.add(nm)
                    out.append({"name": nm, "ttl_hours": float(item.get("ttl_hours", 0) or 0)})
            elif isinstance(item, str) and item.strip() and item.strip() not in seen:
                seen.add(item.strip())
                out.append({"name": item.strip(), "ttl_hours": 0.0})
        return out

    def _get_bot_states_list(self, bot):
        out = []
        seen = set()
        for item in (bot.get("bot_states") or []):
            nm = str(item or "").strip()
            if nm and nm not in seen:
                seen.add(nm)
                out.append(nm)
        return out

    def _get_bot_vars_list_full(self, bot):
        out = []
        seen = set()
        for item in (bot.get("bot_vars") or []):
            if isinstance(item, dict):
                nm = str(item.get("name") or "").strip()
                if nm and nm not in seen:
                    seen.add(nm)
                    out.append({
                        "name": nm,
                        "ttl_hours": float(item.get("ttl_hours", 0) or 0),
                        "custom_ttl": bool(item.get("custom_ttl", False)),
                    })
            elif isinstance(item, str) and item.strip() and item.strip() not in seen:
                seen.add(item.strip())
                out.append({"name": item.strip(), "ttl_hours": 0.0, "custom_ttl": False})
        return out

    def _update_bot_var_ttl_preset(self, bot_id, var_name, preset_idx, ttl_presets):
        def _upd(b):
            vlist = self._get_bot_vars_list_full(b)
            for entry in vlist:
                if entry["name"] == var_name:
                    if 0 <= preset_idx < len(ttl_presets):
                        entry["ttl_hours"] = float(ttl_presets[preset_idx])
                        entry["custom_ttl"] = False
                    else:
                        entry["custom_ttl"] = True
                    break
            b["bot_vars"] = vlist
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _update_bot_var_ttl_hours(self, bot_id, var_name, raw_val):
        ttl_v = max(0.0, self._parse_float_safe(raw_val, 0.0))
        def _upd(b):
            vlist = self._get_bot_vars_list_full(b)
            for entry in vlist:
                if entry["name"] == var_name:
                    entry["ttl_hours"] = ttl_v
                    entry["custom_ttl"] = True
                    break
            b["bot_vars"] = vlist
        self._update_bot(bot_id, _upd)

    def _confirm_delete_bot_var(self, bot_id, var_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_var_title'))
        builder.set_message(self._t('delete_var_confirm', name=var_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                b["bot_vars"] = [x for x in self._get_bot_vars_list_full(b) if x["name"] != var_name]
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_delete_bot_state(self, bot_id, state_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_state_title'))
        builder.set_message(self._t('delete_state_confirm', name=state_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                b["bot_states"] = [x for x in self._get_bot_states_list(b) if x != state_name]
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_delete_user_column(self, bot_id, col_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_column'))
        builder.set_message(self._t('delete_column_confirm', name=col_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_user_column(bot_id, col_name)
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _delete_user_column(self, bot_id, col_name):
        snap = [None, {}]
        def _upd(b):
            cl = b.get("user_columns") or []
            if col_name in cl:
                snap[0] = cl.index(col_name)
            b["user_columns"] = [c for c in cl if c != col_name]
            for uid, u in (b.get("users") or {}).items():
                if isinstance(u.get("data"), dict) and col_name in u["data"]:
                    snap[1][uid] = u["data"].pop(col_name)
        self._update_bot(bot_id, _upd)
        self._reload_ui()
        if snap[0] is not None:
            idx_old, saved_vals = snap
            def on_undo():
                def _rest(b):
                    cl = b.setdefault("user_columns", [])
                    if col_name not in cl:
                        cl.insert(max(0, min(idx_old, len(cl))), col_name)
                    for uid, val in saved_vals.items():
                        u = (b.get("users") or {}).get(uid)
                        if u is not None:
                            u.setdefault("data", {})[col_name] = val
                self._update_bot(bot_id, _rest)
                self._reload_ui()
            run_on_ui_thread(lambda: BulletinHelper.show_with_button(self._t('column_deleted'), getattr(R_tg.raw, 'done', 0), self._t('undo'), on_undo, None))

    def _pick_user_cell_to_edit(self, bot_id, uid_key):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        cols = list(bot.get("user_columns") or [])
        if not cols:
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('no_columns_created')))
            return
        u = (bot.get("users") or {}).get(str(uid_key)) or {}
        udata = u.get("data") or {}
        opts = [(str(c), str(udata.get(c) or "-")) for c in cols]
        def _on_sel(which):
            cn = cols[which]
            class _OpenCellRun(dynamic_proxy(Runnable)):
                def run(self_r):
                    self._edit_user_cell_dialog(bot_id, uid_key, cn)
            AndroidUtilities.runOnUIThread(_OpenCellRun(), 140)
        self._show_templates_action_sheet(self._t('edit_user_data'), opts, _on_sel)

    def _get_user_var(self, u_record, name):
        if not isinstance(u_record, dict):
            return ""
        vmap = u_record.get("vars") or {}
        entry = vmap.get(str(name))
        if not isinstance(entry, dict):
            return ""
        exp = float(entry.get("expires_at") or 0)
        if exp > 0 and time.time() > exp:
            return ""
        return str(entry.get("value") or "")

    def _prune_expired_vars(self, u_record):
        if not isinstance(u_record, dict):
            return
        vmap = u_record.get("vars")
        if not isinstance(vmap, dict):
            return
        now = time.time()
        dead = [k for k, v in vmap.items() if isinstance(v, dict) and float(v.get("expires_at") or 0) > 0 and now > float(v.get("expires_at") or 0)]
        for k in dead:
            vmap.pop(k, None)

    def _set_user_var(self, bot_id, uid_s, name, val, mode="set", ttl_hours=12.0):
        name = str(name or "").strip()
        if not name or not uid_s:
            return
        def _upd(b):
            u = b.setdefault("users", {}).setdefault(str(uid_s), {"id": str(uid_s), "username": "", "name": str(uid_s), "clicks": 0, "commands": 0})
            self._prune_expired_vars(u)
            vmap = u.setdefault("vars", {})
            cur = self._get_user_var(u, name)
            new_val = str(val or "")
            if mode == "add":
                try:
                    c_num = float(cur or 0)
                    a_num = float(new_val or 0)
                    res = c_num + a_num
                    new_val = str(int(res)) if res.is_integer() else str(res)
                except Exception:
                    new_val = str(cur) + new_val
            elif mode == "append":
                new_val = str(cur) + new_val
            exp = (time.time() + float(ttl_hours) * 3600.0) if float(ttl_hours or 0) > 0 else 0
            vmap[name] = {"value": new_val, "expires_at": exp}
        self._update_bot(bot_id, _upd)

    def _delete_user_var(self, bot_id, uid_s, name):
        name = str(name or "").strip()
        if not uid_s:
            return
        def _upd(b):
            u = (b.get("users") or {}).get(str(uid_s))
            if not u:
                return
            if not name or name == "*":
                u["vars"] = {}
            elif isinstance(u.get("vars"), dict):
                u["vars"].pop(name, None)
        self._update_bot(bot_id, _upd)

    def _add_user_state(self, bot_id, uid_s, state):
        st = str(state or "").strip()
        if not st or not uid_s:
            return
        def _upd(b):
            u = b.setdefault("users", {}).setdefault(str(uid_s), {"id": str(uid_s), "username": "", "name": str(uid_s), "clicks": 0, "commands": 0})
            sts = u.setdefault("states", [])
            if st not in sts:
                sts.append(st)
        self._update_bot(bot_id, _upd)

    def _remove_user_state(self, bot_id, uid_s, state):
        st = str(state or "").strip()
        if not uid_s:
            return
        def _upd(b):
            u = (b.get("users") or {}).get(str(uid_s))
            if not u:
                return
            if not st or st == "*":
                u["states"] = []
            elif isinstance(u.get("states"), list):
                u["states"] = [x for x in u["states"] if x != st]
        self._update_bot(bot_id, _upd)

    def _set_user_cell(self, bot_id, uid_s, col, val):
        col = str(col or "").strip()
        if not col or not uid_s:
            return
        def _upd(b):
            cols = b.setdefault("user_columns", [])
            if col not in cols:
                cols.append(col)
            u = b.setdefault("users", {}).setdefault(str(uid_s), {"id": str(uid_s), "username": "", "name": str(uid_s), "clicks": 0, "commands": 0})
            u.setdefault("data", {})[col] = str(val or "")
        self._update_bot(bot_id, _upd)

    def _delete_user_cell(self, bot_id, uid_s, col):
        col = str(col or "").strip()
        if not col or not uid_s:
            return
        def _upd(b):
            u = (b.get("users") or {}).get(str(uid_s))
            if u and isinstance(u.get("data"), dict):
                u["data"].pop(col, None)
        self._update_bot(bot_id, _upd)

    def _eval_step_condition(self, bot, uid_s, step, incoming_text="", user_dict=None, chat_id=None):
        u = ((bot or {}).get("users") or {}).get(str(uid_s)) or {}
        ud = user_dict if isinstance(user_dict, dict) else {}
        ct = step.get("cond_type", "has_state")
        ck = str(step.get("cond_key") or "").strip()
        cv = str(step.get("cond_value") or "")
        cv_s = cv.strip()
        states = list(u.get("states") or [])
        inc_s = str(incoming_text or "")
        first_name = str(ud.get("first_name") or u.get("first_name") or "")
        last_name = str(ud.get("last_name") or u.get("last_name") or "")
        full_name = (f"{first_name} {last_name}".strip() or str(u.get("name") or "")).strip()
        username = str(ud.get("username") or u.get("username") or "").lstrip("@")
        lang = str(ud.get("language_code") or u.get("language_code") or "").strip().lower()
        is_prem = bool(ud.get("is_premium") if "is_premium" in ud else u.get("is_premium", False))
        is_bot_u = bool(ud.get("is_bot") if "is_bot" in ud else u.get("is_bot", False))
        cid_s = str(chat_id if chat_id is not None else "")
        if ct == "has_state":
            return cv_s in states
        if ct == "not_has_state":
            return cv_s not in states
        if ct == "user_id_eq":
            return str(uid_s) == cv_s
        if ct == "user_id_neq":
            return str(uid_s) != cv_s
        if ct == "user_id_in":
            ids_set = {x.strip() for x in cv_s.split(",") if x.strip()}
            return str(uid_s) in ids_set
        if ct == "chat_id_eq":
            return cid_s == cv_s
        if ct == "chat_id_neq":
            return cid_s != cv_s
        if ct == "text_eq":
            return inc_s == cv
        if ct == "text_neq":
            return inc_s != cv
        if ct == "text_contains":
            return cv in inc_s
        if ct == "text_not_contains":
            return cv not in inc_s
        if ct == "text_starts_with":
            return inc_s.startswith(cv)
        if ct == "text_ends_with":
            return inc_s.endswith(cv)
        if ct == "text_empty":
            return not inc_s.strip()
        if ct == "first_name_eq":
            return first_name == cv_s
        if ct == "first_name_contains":
            return cv_s.lower() in first_name.lower()
        if ct == "last_name_eq":
            return last_name == cv_s
        if ct == "last_name_contains":
            return cv_s.lower() in last_name.lower()
        if ct == "full_name_contains":
            return cv_s.lower() in full_name.lower()
        if ct == "username_eq":
            return username.lower() == cv_s.lstrip("@").lower()
        if ct == "username_contains":
            return cv_s.lstrip("@").lower() in username.lower()
        if ct == "has_username":
            return bool(username)
        if ct == "no_username":
            return not bool(username)
        if ct == "lang_eq":
            return lang == cv_s.lower()
        if ct == "lang_neq":
            return lang != cv_s.lower()
        if ct == "is_premium":
            return is_prem
        if ct == "not_premium":
            return not is_prem
        if ct == "is_bot":
            return is_bot_u
        if ct == "not_bot":
            return not is_bot_u
        if ct.startswith("var_"):
            val = self._get_user_var(u, ck)
        elif ct.startswith("cell_"):
            val = str((u.get("data") or {}).get(ck) or "")
        else:
            return False
        if ct.endswith("_empty"):
            return not str(val).strip()
        if ct.endswith("_eq"):
            return str(val) == cv
        if ct.endswith("_neq"):
            return str(val) != cv
        if ct.endswith("_contains"):
            return cv in str(val)
        if ct.endswith("_gt"):
            try:
                return float(val) > float(cv)
            except Exception:
                return False
        if ct.endswith("_lt"):
            try:
                return float(val) < float(cv)
            except Exception:
                return False
        return False

    def _execute_steps(self, bot_id, token, steps, user_dict, chat_id, msg_id=None, incoming_text=""):
        uid_s = str((user_dict or {}).get("id") or "")
        runner = self._runners.get(str(bot_id)) or {}
        for st in (steps or []):
            if runner.get("stop"):
                break
            stype = st.get("type", "")
            bot = self._get_bot(bot_id)
            try:
                if stype == "send_to_user":
                    if chat_id:
                        mid = str(st.get("message_id") or "")
                        m_obj = next((m for m in ((bot or {}).get("messages") or []) if str(m.get("id")) == mid), None) if mid else None
                        if m_obj:
                            txt = self._render_placeholders_dict(m_obj.get("text") or "", user_dict, bot=bot, incoming_text=incoming_text)
                            mk = self._build_markup(m_obj.get("buttons"))
                            self._send_bot_message(token, chat_id, txt, mk, handler=m_obj, user=user_dict)
                        else:
                            txt = self._render_placeholders_dict(st.get("text") or "", user_dict, bot=bot, incoming_text=incoming_text)
                            if txt:
                                self._tg_api_post(token, "sendMessage", {"chat_id": chat_id, "text": txt})
                elif stype == "forward_to_id":
                    if chat_id and msg_id:
                        _raw_tids = [x.strip() for x in str(st.get("target_id") or "").split(",") if x.strip()]
                        if not _raw_tids:
                            _raw_tids = [str(chat_id)]
                        for tid in _raw_tids:
                            self._tg_api_post(token, "forwardMessage", {
                                "chat_id": tid,
                                "from_chat_id": chat_id,
                                "message_id": msg_id,
                            })
                elif stype == "notify_id":
                    mid = str(st.get("message_id") or "")
                    m_obj = next((m for m in ((bot or {}).get("messages") or []) if str(m.get("id")) == mid), None) if mid else None
                    _raw_tids = [x.strip() for x in str(st.get("target_id") or "").split(",") if x.strip()]
                    if not _raw_tids and chat_id:
                        _raw_tids = [str(chat_id)]
                    for tid in _raw_tids:
                        if m_obj:
                            txt = self._render_placeholders_dict(m_obj.get("text") or "", user_dict, bot=bot, incoming_text=incoming_text)
                            mk = self._build_markup(m_obj.get("buttons"))
                            self._send_bot_message(token, tid, txt, mk, handler=m_obj, user=user_dict)
                        else:
                            txt = self._render_placeholders_dict(st.get("text") or "", user_dict, bot=bot, incoming_text=incoming_text)
                            if txt:
                                self._tg_api_post(token, "sendMessage", {"chat_id": tid, "text": txt})
                elif stype == "add_state":
                    self._add_user_state(bot_id, uid_s, st.get("state"))
                elif stype == "remove_state":
                    self._remove_user_state(bot_id, uid_s, st.get("state"))
                elif stype == "set_var":
                    _vn_rt = str(st.get("name") or "").strip()
                    _ttl_rt = float(st.get("ttl_hours", 0) or 0)
                    for _bv in self._get_bot_vars_list(bot or {}):
                        if _bv["name"] == _vn_rt:
                            _ttl_rt = float(_bv["ttl_hours"] or 0)
                            break
                    self._set_user_var(
                        bot_id, uid_s,
                        _vn_rt,
                        self._render_placeholders_dict(st.get("value") or "", user_dict, bot=bot, incoming_text=incoming_text),
                        mode=st.get("mode", "set"),
                        ttl_hours=_ttl_rt,
                    )
                elif stype == "delete_var":
                    self._delete_user_var(bot_id, uid_s, st.get("name"))
                elif stype == "set_cell":
                    col = str(st.get("column") or "").strip()
                    r_val = self._render_placeholders_dict(st.get("value") or "", user_dict, bot=bot, incoming_text=incoming_text)
                    old_v = ((bot.get("users") or {}).get(uid_s) or {}).get("data", {}).get(col, "")
                    new_v = self._compute_cell_value(old_v, st, r_val)
                    self._set_user_cell(bot_id, uid_s, col, new_v)
                elif stype == "delete_cell":
                    self._delete_user_cell(bot_id, uid_s, st.get("column"))
                elif stype == "write_log":
                    lvl = str(st.get("level") or "INFO")
                    ltxt = self._render_placeholders_dict(st.get("text") or "", user_dict, bot=bot, incoming_text=incoming_text)
                    self._bot_log(bot_id, lvl, ltxt)
                elif stype == "block_user":
                    t_uid = str(st.get("target_id") or "").strip() or uid_s
                    blk = (st.get("action", "block") == "block")
                    if t_uid:
                        def _upd_blk(b, _tu=t_uid, _fl=blk):
                            u = b.setdefault("users", {}).setdefault(_tu, {"id": _tu, "username": "", "name": _tu, "clicks": 0, "commands": 0})
                            u["blocked"] = _fl
                        self._update_bot(bot_id, _upd_blk)
                elif stype == "delay":
                    sec = max(0.0, float(st.get("seconds", 1) or 0))
                    end_t = time.time() + sec
                    while time.time() < end_t:
                        if runner.get("stop"):
                            break
                        time.sleep(min(0.25, max(0.01, end_t - time.time())))
                elif stype == "if_else":
                    ok = self._eval_step_condition(bot, uid_s, st, incoming_text=incoming_text, user_dict=user_dict, chat_id=chat_id)
                    branch = st.get("then_steps") if ok else st.get("else_steps")
                    self._execute_steps(bot_id, token, branch, user_dict, chat_id, msg_id=msg_id, incoming_text=incoming_text)
                elif stype == "python_code":
                    code = str(st.get("code") or "")
                    if code.strip():
                        u_rec = ((bot or {}).get("users") or {}).get(uid_s) or {}
                        self._prune_expired_vars(u_rec)
                        self._exec_regular_python_step_sandboxed(
                            bot_id, token, code, u_rec, user_dict, uid_s, chat_id, msg_id, incoming_text
                        )
            except Exception as se:
                self._bot_log(bot_id, "ERROR", f"Function step '{stype}' error: {se}")

    def _exec_regular_python_step_sandboxed(self, bot_id, token, code, u_rec, user_dict, uid_s, chat_id, msg_id, incoming_text, timeout=15.0):
        bot_cfg = self._get_bot(bot_id) or {}
        sb_dir = bot_cfg.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        deps_dir = bot_cfg.get("deps_dir") or os.path.join(sb_dir, "deps")
        files_dir = bot_cfg.get("files_dir") or os.path.join(sb_dir, "files")
        for _d in (sb_dir, deps_dir, files_dir):
            try:
                os.makedirs(_d, exist_ok=True)
            except Exception:
                pass
        snap_states = list(u_rec.get("states") or [])
        snap_vars = {k: v.get("value") for k, v in (u_rec.get("vars") or {}).items() if isinstance(v, dict)}
        snap_data = dict(u_rec.get("data") or {})

        def _apply_actions(actions):
            for act in (actions or []):
                if not isinstance(act, dict):
                    continue
                kind = act.get("op")
                try:
                    if kind == "send":
                        self._tg_api_post(token, "sendMessage", {"chat_id": str(act.get("tid")), "text": str(act.get("t"))})
                    elif kind == "forward" and chat_id and msg_id:
                        self._tg_api_post(token, "forwardMessage", {"chat_id": str(act.get("tid")), "from_chat_id": chat_id, "message_id": msg_id})
                    elif kind == "log":
                        self._bot_log(bot_id, str(act.get("lvl") or "INFO"), str(act.get("t") or ""))
                    elif kind == "set_var":
                        self._set_user_var(bot_id, uid_s, act.get("k"), act.get("v"), mode=act.get("mode", "set"), ttl_hours=act.get("ttl_hours", 12))
                    elif kind == "del_var":
                        self._delete_user_var(bot_id, uid_s, act.get("k"))
                    elif kind == "add_state":
                        self._add_user_state(bot_id, uid_s, act.get("s"))
                    elif kind == "remove_state":
                        self._remove_user_state(bot_id, uid_s, act.get("s"))
                    elif kind == "set_cell":
                        self._set_user_cell(bot_id, uid_s, act.get("col"), act.get("v"))
                    elif kind == "delete_cell":
                        self._delete_user_cell(bot_id, uid_s, act.get("col"))
                    elif kind == "block":
                        _fl = bool(act.get("flag", True))
                        self._update_bot(bot_id, lambda b, _f=_fl: b.setdefault("users", {}).setdefault(uid_s, {"id": uid_s}).__setitem__("blocked", _f))
                except Exception as ae:
                    self._bot_log(bot_id, "ERROR", f"Sandbox step action '{kind}' error: {ae}")

        if os.name == "posix" and hasattr(os, "fork"):
            import select
            import signal
            r_fd, w_fd = os.pipe()
            try:
                pid = os.fork()
            except Exception:
                for fd in (r_fd, w_fd):
                    try:
                        os.close(fd)
                    except Exception:
                        pass
                pid = None
            if pid == 0:
                result = {"actions": [], "error": None}
                try:
                    os.close(r_fd)
                    try:
                        os.chdir(files_dir)
                    except Exception:
                        pass
                    if deps_dir not in sys.path:
                        sys.path.insert(0, deps_dir)
                    _acts = result["actions"]
                    _l_states = list(snap_states)
                    _l_vars = dict(snap_vars)
                    _l_data = dict(snap_data)

                    def _get_var(k):
                        return _l_vars.get(k)

                    def _set_var(k, v, ttl_hours=12, mode="set"):
                        if mode == "set":
                            _l_vars[k] = v
                        _acts.append({"op": "set_var", "k": k, "v": v, "ttl_hours": ttl_hours, "mode": mode})

                    def _del_var(k):
                        _l_vars.pop(k, None)
                        _acts.append({"op": "del_var", "k": k})

                    def _add_state(s):
                        ss = str(s).strip()
                        if ss and ss not in _l_states:
                            _l_states.append(ss)
                        _acts.append({"op": "add_state", "s": ss})

                    def _remove_state(s):
                        ss = str(s).strip()
                        if ss in _l_states:
                            _l_states.remove(ss)
                        _acts.append({"op": "remove_state", "s": ss})

                    def _set_cell(col, v):
                        _l_data[col] = str(v)
                        _acts.append({"op": "set_cell", "col": col, "v": v})

                    def _del_cell(col):
                        _l_data.pop(col, None)
                        _acts.append({"op": "delete_cell", "col": col})

                    env = {
                        "bot_id": bot_id,
                        "token": token,
                        "user": user_dict,
                        "uid": uid_s,
                        "chat_id": chat_id,
                        "message_id": msg_id,
                        "text": incoming_text,
                        "states": _l_states,
                        "vars": _l_vars,
                        "data": _l_data,
                        "send": lambda tid, t: _acts.append({"op": "send", "tid": str(tid), "t": str(t)}),
                        "forward": lambda tid: _acts.append({"op": "forward", "tid": str(tid)}),
                        "log": lambda t, lvl="INFO": _acts.append({"op": "log", "lvl": str(lvl), "t": str(t)}),
                        "get_var": _get_var,
                        "set_var": _set_var,
                        "del_var": _del_var,
                        "has_state": lambda s: str(s).strip() in _l_states,
                        "add_state": _add_state,
                        "remove_state": _remove_state,
                        "get_cell": lambda col: str(_l_data.get(col) or ""),
                        "set_cell": _set_cell,
                        "delete_cell": _del_cell,
                        "block": lambda flag=True: _acts.append({"op": "block", "flag": bool(flag)}),
                    }
                    exec(code, {"__builtins__": __builtins__}, env)
                except BaseException as ce:
                    result["error"] = f"{type(ce).__name__}: {ce}"
                try:
                    raw = json.dumps(result, ensure_ascii=False, default=str).encode("utf-8")
                    with os.fdopen(w_fd, "wb") as wf:
                        wf.write(raw)
                except Exception:
                    try:
                        os.close(w_fd)
                    except Exception:
                        pass
                os._exit(0)
            elif pid is not None:
                try:
                    os.close(w_fd)
                except Exception:
                    pass
                chunks = []
                deadline = time.time() + float(timeout or 15.0)
                try:
                    while True:
                        rem = deadline - time.time()
                        if rem <= 0:
                            try:
                                os.kill(pid, signal.SIGKILL)
                            except Exception:
                                pass
                            self._bot_log(bot_id, "ERROR", f"Python step timed out after {int(timeout)}s in sandbox")
                            break
                        ready, _, _ = select.select([r_fd], [], [], min(0.5, rem))
                        if ready:
                            part = os.read(r_fd, 65536)
                            if not part:
                                break
                            chunks.append(part)
                        else:
                            done_pid, _ = os.waitpid(pid, os.WNOHANG)
                            if done_pid == pid:
                                break
                finally:
                    try:
                        os.close(r_fd)
                    except Exception:
                        pass
                    try:
                        os.waitpid(pid, 0)
                    except Exception:
                        pass
                if chunks:
                    try:
                        res = json.loads(b"".join(chunks).decode("utf-8", errors="replace"))
                        _apply_actions(res.get("actions"))
                        if res.get("error"):
                            self._bot_log(bot_id, "ERROR", f"Sandbox python step error: {res['error']}")
                    except Exception as pe:
                        self._bot_log(bot_id, "ERROR", f"Sandbox python step decode error: {pe}")
                return

        def _thread_exec():
            env = {
                "bot_id": bot_id,
                "token": token,
                "user": user_dict,
                "uid": uid_s,
                "chat_id": chat_id,
                "message_id": msg_id,
                "text": incoming_text,
                "states": list(snap_states),
                "vars": dict(snap_vars),
                "data": dict(snap_data),
                "send": lambda tid, t: self._tg_api_post(token, "sendMessage", {"chat_id": str(tid), "text": str(t)}),
                "forward": lambda tid: self._tg_api_post(token, "forwardMessage", {"chat_id": str(tid), "from_chat_id": chat_id, "message_id": msg_id}) if (chat_id and msg_id) else None,
                "log": lambda t, lvl="INFO": self._bot_log(bot_id, lvl, str(t)),
                "get_var": lambda k: self._get_user_var(u_rec, k),
                "set_var": lambda k, v, ttl_hours=12, mode="set": self._set_user_var(bot_id, uid_s, k, v, mode=mode, ttl_hours=ttl_hours),
                "del_var": lambda k: self._delete_user_var(bot_id, uid_s, k),
                "has_state": lambda s: str(s).strip() in (u_rec.get("states") or []),
                "add_state": lambda s: self._add_user_state(bot_id, uid_s, s),
                "remove_state": lambda s: self._remove_user_state(bot_id, uid_s, s),
                "get_cell": lambda col: str((u_rec.get("data") or {}).get(col) or ""),
                "set_cell": lambda col, v: self._set_user_cell(bot_id, uid_s, col, v),
                "delete_cell": lambda col: self._delete_user_cell(bot_id, uid_s, col),
                "block": lambda flag=True: self._update_bot(bot_id, lambda b: b.setdefault("users", {}).setdefault(uid_s, {"id": uid_s}).__setitem__("blocked", bool(flag))),
            }
            exec(code, {"__builtins__": __builtins__}, env)

        _th_err = [None]
        def _run_th():
            try:
                _thread_exec()
            except Exception as te:
                _th_err[0] = te
        _t = threading.Thread(target=_run_th, daemon=True)
        _t.start()
        _t.join(timeout=float(timeout or 15.0))
        if _th_err[0] is not None:
            self._bot_log(bot_id, "ERROR", f"Sandbox python step error: {_th_err[0]}")

    def _execute_handler_functions(self, bot_id, token, handler, user_dict, chat_id, msg_id=None, incoming_text=""):
        fn_ids = (handler or {}).get("functions") or []
        if not fn_ids:
            return
        bot = self._get_bot(bot_id)
        if not bot:
            return
        fn_map = {str(f.get("id")): f for f in (bot.get("functions") or [])}
        for fid in fn_ids:
            fn_obj = fn_map.get(str(fid))
            if fn_obj:
                self._execute_steps(bot_id, token, fn_obj.get("steps") or [], user_dict, chat_id, msg_id=msg_id, incoming_text=incoming_text)

    def _resolve_handler_messages(self, bot_cfg, handler):
        mids = self._get_handler_message_ids(handler)
        if not mids:
            if not (handler.get("functions") or []) or any(handler.get(k) for k in ("text", "source", "rich_photos", "rich_documents", "buttons")):
                return [handler]
            return []
        msg_map = {str(m.get("id")): m for m in ((bot_cfg or {}).get("messages") or [])}
        res = []
        for mid in mids:
            m = msg_map.get(str(mid))
            if m is not None:
                res.append(m)
        return res

    def _handler_has_payload(self, h, bot_cfg=None):
        if not isinstance(h, dict):
            return True
        mids = self._get_handler_message_ids(h)
        if not (h.get("functions") or []) and not mids:
            return True
        targets = self._resolve_handler_messages(bot_cfg, h) if bot_cfg else [h]
        for target in targets:
            if str(target.get("text") or "").strip() or str(target.get("source") or "").strip():
                return True
            if target.get("rich_photos") or target.get("rich_documents") or target.get("buttons"):
                return True
        return False

    def _sync_bot_commands(self, bot_cfg):
        try:
            token = bot_cfg.get("token") or ""
            cmds = []
            for ch in (bot_cfg.get("handlers") or {}).get("commands", []):
                if ch.get("show_in_menu"):
                    c_name = str(ch.get("trigger") or "").lstrip("/").strip().lower()
                    if not c_name:
                        continue
                    c_desc = str(ch.get("command_description") or c_name).strip()[:256]
                    cmds.append({"command": c_name, "description": c_desc})
            self._tg_api_post(token, "setMyCommands", {"commands": cmds}, timeout=15)
        except Exception as e:
            self._bot_log(bot_cfg.get("id"), "ERROR", f"setMyCommands error: {e}")

    def _run_bot_loop(self, bot_id, runner):
        offset = 0
        bot_cfg = self._get_bot(bot_id)
        if not bot_cfg:
            runner["running"] = False
            return
        token = bot_cfg.get("token") or ""
        try:
            self._tg_api_post(token, "deleteWebhook", {"drop_pending_updates": False}, timeout=10)
        except Exception:
            pass
        self._sync_bot_commands(bot_cfg)
        import queue as _bb_queue
        _upd_q = _bb_queue.Queue(maxsize=128)
        _pool_size = 4

        def _upd_worker():
            while True:
                item = _upd_q.get()
                if item is None:
                    _upd_q.task_done()
                    break
                try:
                    self._process_update(bot_id, token, item)
                except Exception as ue:
                    self._bot_log(bot_id, "ERROR", f"Update worker error: {ue}")
                finally:
                    _upd_q.task_done()

        _workers = []
        for _ in range(_pool_size):
            _wt = threading.Thread(target=_upd_worker, daemon=True)
            _wt.start()
            _workers.append(_wt)

        err_streak = 0
        try:
            while runner.get("running") and not runner["stop_event"].is_set():
                try:
                    updates = self._tg_api_post(token, "getUpdates", {
                        "offset": offset,
                        "timeout": 20,
                        "allowed_updates": ["message", "callback_query", "message_reaction"],
                    }, timeout=30)
                    err_streak = 0
                    if not runner.get("running"):
                        break
                    for upd in (updates or []):
                        offset = max(offset, int(upd.get("update_id", 0)) + 1)
                        try:
                            _upd_q.put(upd, timeout=1.0)
                        except _bb_queue.Full:
                            self._bot_log(bot_id, "WARN", "Update queue full, processing inline")
                            try:
                                self._process_update(bot_id, token, upd)
                            except Exception as ue:
                                self._bot_log(bot_id, "ERROR", f"Update inline error: {ue}")
                except Exception as e:
                    if not runner.get("running"):
                        break
                    err_s = str(e)
                    is_transient = any(k in err_s for k in ("UNEXPECTED_EOF_WHILE_READING", "502", "503", "504", "429", "timed out", "Connection reset", "RemoteDisconnected"))
                    err_streak += 1
                    self._bot_log(bot_id, "ERROR", f"Polling error: {err_s}")
                    if not is_transient or err_streak >= 4:
                        self._show_error_bulletin(self._t('bot_error'), err_s)
                    runner["stop_event"].wait(2.5 if is_transient else 5.0)
        finally:
            for _ in _workers:
                try:
                    _upd_q.put_nowait(None)
                except Exception:
                    pass
        runner["running"] = False
        if self._runners.get(str(bot_id)) is runner:
            started = runner.get("started_at", 0)
            if started:
                elapsed = max(0, time.time() - started)
                try:
                    self._update_bot(bot_id, lambda b: b.update({"total_active_sec": float(b.get("total_active_sec", 0)) + elapsed}))
                except Exception:
                    pass
            self._runners.pop(str(bot_id), None)
            try:
                self._reload_ui()
            except Exception:
                pass

    def _process_update(self, bot_id, token, upd):
        cfg = self._get_bot(bot_id)
        if not cfg:
            return
        handlers = cfg.get("handlers") or {}
        if "message" in upd and isinstance(upd["message"], dict):
            msg = upd["message"]
            chat_id = (msg.get("chat") or {}).get("id")
            msg_id = msg.get("message_id")
            user = msg.get("from") or {}
            txt = msg.get("text") or ""
            if not chat_id:
                return
            uid_s = str(user.get("id") or "")
            if uid_s and ((cfg.get("users") or {}).get(uid_s) or {}).get("blocked"):
                return
            try:
                _rep_m = msg.get("reply_to_message") if isinstance(msg.get("reply_to_message"), dict) else None
                _in_txt = self._extract_incoming_chat_text(msg) if hasattr(self, "_extract_incoming_chat_text") else txt
                _has_in_media = any(msg.get(k) for k in ("photo", "sticker", "animation", "video_note", "video", "voice", "audio", "document", "location", "contact", "poll", "checklist"))
                if _has_in_media and bool(cfg.get("save_chats", False)) and hasattr(self, "_download_and_append_incoming_media"):
                    self._download_and_append_incoming_media(
                        bot_id, token, chat_id, msg, _in_txt,
                        msg_id=msg_id,
                        reply_to=_rep_m.get("message_id") if _rep_m else None,
                        reply_text=self._extract_incoming_chat_text(_rep_m) if (_rep_m and hasattr(self, "_extract_incoming_chat_text")) else None,
                        ts=msg.get("date"),
                        entities=msg.get("entities") or msg.get("caption_entities"),
                    )
                elif _in_txt and hasattr(self, "_append_chat_message"):
                    self._append_chat_message(
                        bot_id, chat_id, "in", _in_txt,
                        msg_id=msg_id,
                        reply_to=_rep_m.get("message_id") if _rep_m else None,
                        reply_text=self._extract_incoming_chat_text(_rep_m) if (_rep_m and hasattr(self, "_extract_incoming_chat_text")) else None,
                        ts=msg.get("date"),
                        entities=msg.get("entities") or msg.get("caption_entities"),
                    )
            except Exception:
                pass
            if not txt:
                return
            try:
                if txt.startswith("/"):
                    parts = txt.split(maxsplit=1)
                    cmd = parts[0].lstrip("/").split("@")[0]
                    arg = parts[1].strip() if len(parts) > 1 else ""
                    if cmd == "start" and arg:
                        for lh in handlers.get("links", []):
                            if str(lh.get("trigger") or "").strip() == arg:
                                self._record_user_stat(bot_id, user, is_command=True)
                                self._bot_log(bot_id, "INFO", f"User {user.get('id')} triggered link /start {arg}")
                                self._execute_handler_functions(bot_id, token, lh, user, chat_id, msg_id=msg_id, incoming_text=txt)
                                if self._handler_has_payload(lh, self._get_bot(bot_id)):
                                    fresh_cfg = self._get_bot(bot_id)
                                    msg_src = self._resolve_handler_message(fresh_cfg, lh)
                                    resp = self._render_placeholders_dict(msg_src.get("text"), user, bot=fresh_cfg, incoming_text=txt)
                                    mk = self._build_markup(msg_src.get("buttons"))
                                    _sr = self._send_bot_message(token, chat_id, resp, mk, handler=msg_src, user=user)
                                    self._record_bot_sent_chat_message(bot_id, chat_id, resp, _sr, msg_src)
                                return
                    for ch in handlers.get("commands", []):
                        ctrig = str(ch.get("trigger") or "").lstrip("/").strip()
                        if ctrig == cmd:
                            self._record_user_stat(bot_id, user, is_command=True)
                            self._bot_log(bot_id, "INFO", f"User {user.get('id')} triggered /{cmd}")
                            self._execute_handler_functions(bot_id, token, ch, user, chat_id, msg_id=msg_id, incoming_text=txt)
                            fresh_cfg = self._get_bot(bot_id)
                            if self._handler_has_payload(ch, fresh_cfg):
                                for msg_src in self._resolve_handler_messages(fresh_cfg, ch):
                                    resp = self._render_placeholders_dict(msg_src.get("text"), user, bot=fresh_cfg, incoming_text=txt)
                                    mk = self._build_markup(msg_src.get("buttons"))
                                    _sr = self._send_bot_message(token, chat_id, resp, mk, handler=msg_src, user=user)
                                    self._record_bot_sent_chat_message(bot_id, chat_id, resp, _sr, msg_src)
                            return
                catch_all_th = None
                for th in handlers.get("texts", []):
                    t_trig = str(th.get("trigger") or "")
                    if t_trig == "":
                        if catch_all_th is None:
                            catch_all_th = th
                        continue
                    if t_trig == txt:
                        self._record_user_stat(bot_id, user, is_command=True)
                        self._bot_log(bot_id, "INFO", f"User {user.get('id')} triggered text '{txt}'")
                        self._execute_handler_functions(bot_id, token, th, user, chat_id, msg_id=msg_id, incoming_text=txt)
                        fresh_cfg = self._get_bot(bot_id)
                        if self._handler_has_payload(th, fresh_cfg):
                            for msg_src in self._resolve_handler_messages(fresh_cfg, th):
                                resp = self._render_placeholders_dict(msg_src.get("text"), user, bot=fresh_cfg, incoming_text=txt)
                                mk = self._build_markup(msg_src.get("buttons"))
                                _sr = self._send_bot_message(token, chat_id, resp, mk, handler=msg_src, user=user)
                                self._record_bot_sent_chat_message(bot_id, chat_id, resp, _sr, msg_src)
                        return
                if catch_all_th is not None:
                    self._record_user_stat(bot_id, user, is_command=True)
                    self._bot_log(bot_id, "INFO", f"User {user.get('id')} triggered catch-all text")
                    self._execute_handler_functions(bot_id, token, catch_all_th, user, chat_id, msg_id=msg_id, incoming_text=txt)
                    fresh_cfg = self._get_bot(bot_id)
                    if self._handler_has_payload(catch_all_th, fresh_cfg):
                        for msg_src in self._resolve_handler_messages(fresh_cfg, catch_all_th):
                            resp = self._render_placeholders_dict(msg_src.get("text"), user, bot=fresh_cfg, incoming_text=txt)
                            mk = self._build_markup(msg_src.get("buttons"))
                            _sr = self._send_bot_message(token, chat_id, resp, mk, handler=msg_src, user=user)
                            self._record_bot_sent_chat_message(bot_id, chat_id, resp, _sr, msg_src)
                    return
            except Exception as he:
                self._bot_log(bot_id, "ERROR", f"Message handler error: {he}")
                self._show_error_bulletin(self._t('bot_error'), str(he))
        elif "callback_query" in upd and isinstance(upd["callback_query"], dict):
            cb = upd["callback_query"]
            cb_id = cb.get("id")
            user = cb.get("from") or {}
            data_val = cb.get("data") or ""
            msg = cb.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            message_id = msg.get("message_id")
            uid_s = str(user.get("id") or "")
            if uid_s and ((cfg.get("users") or {}).get(uid_s) or {}).get("blocked"):
                try:
                    self._tg_api_post(token, "answerCallbackQuery", {"callback_query_id": cb_id}, timeout=10)
                except Exception:
                    pass
                return
            try:
                for cbh in handlers.get("callbacks", []):
                    if str(cbh.get("trigger") or "") == data_val:
                        self._record_user_stat(bot_id, user, is_click=True)
                        self._bot_log(bot_id, "INFO", f"User {user.get('id')} clicked callback '{data_val}'")
                        try:
                            self._tg_api_post(token, "answerCallbackQuery", {"callback_query_id": cb_id}, timeout=10)
                        except Exception:
                            pass
                        self._execute_handler_functions(bot_id, token, cbh, user, chat_id, msg_id=message_id, incoming_text=data_val)
                        fresh_cfg = self._get_bot(bot_id)
                        if self._handler_has_payload(cbh, fresh_cfg):
                            for m_i, msg_src in enumerate(self._resolve_handler_messages(fresh_cfg, cbh)):
                                resp = self._render_placeholders_dict(msg_src.get("text"), user, bot=fresh_cfg, incoming_text=data_val)
                                mk = self._build_markup(msg_src.get("buttons"))
                                if m_i == 0 and cbh.get("replace_message") and chat_id and message_id:
                                    self._edit_bot_message(token, chat_id, message_id, resp, mk, handler=msg_src, user=user)
                                elif chat_id:
                                    _sr = self._send_bot_message(token, chat_id, resp, mk, handler=msg_src, user=user)
                                    self._record_bot_sent_chat_message(bot_id, chat_id, resp, _sr, msg_src)
                        return
                try:
                    self._tg_api_post(token, "answerCallbackQuery", {"callback_query_id": cb_id}, timeout=10)
                except Exception:
                    pass
            except Exception as ce:
                self._bot_log(bot_id, "ERROR", f"Callback handler error: {ce}")
                self._show_error_bulletin(self._t('bot_error'), str(ce))
        elif "message_reaction" in upd and isinstance(upd["message_reaction"], dict):
            try:
                if hasattr(self, "_handle_incoming_message_reaction"):
                    self._handle_incoming_message_reaction(bot_id, upd["message_reaction"])
            except Exception as mre:
                self._bot_log(bot_id, "ERROR", f"message_reaction error: {mre}")

    def _open_log_external(self, bot_id):
        try:
            log_path = self._get_bot_log_path(bot_id)
            if not os.path.exists(log_path) or os.path.getsize(log_path) == 0:
                BulletinHelper.show_with_button(
                    self._t('log_empty'),
                    getattr(R_tg.raw, 'info', 0) or getattr(R_tg.raw, 'done', 0),
                    self._t('configure_btn'),
                    lambda: self._show_log_settings_sheet(bot_id),
                    None
                )
                return
            txt_path = os.path.join(get_cache_dir(), f"bot_{bot_id}.log.txt")
            shutil.copyfile(log_path, txt_path)
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            prov = frag.getResourceProvider() if hasattr(frag, "getResourceProvider") else None
            AndroidUtilities.openForView(File(txt_path), f"bot_{bot_id}.log.txt", "text/plain", act, prov, False)
        except Exception as e:
            self._show_error_bulletin(self._t('log_open_error'), str(e))

    def _confirm_clear_log(self, bot_id, sheet_ref=None):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('clear_log_title'))
        builder.set_message(self._t('clear_log_confirm'))
        def on_clear(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            if sheet_ref is not None:
                try:
                    sheet_ref.dismiss()
                except Exception:
                    pass
            try:
                with open(self._get_bot_log_path(bot_id), "w", encoding="utf-8") as f:
                    f.write("")
                BulletinHelper.show_success(self._t('log_cleared'))
            except Exception as e:
                self._show_error_bulletin(self._t('log_open_error'), str(e))
        builder.set_positive_button(self._t('clear_log'), on_clear)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _open_bot_log(self, bot_id):
        try:
            log_path = self._get_bot_log_path(bot_id)
            if not os.path.exists(log_path) or os.path.getsize(log_path) == 0:
                BulletinHelper.show_with_button(
                    self._t('log_empty'),
                    getattr(R_tg.raw, 'info', 0) or getattr(R_tg.raw, 'done', 0),
                    self._t('configure_btn'),
                    lambda: self._show_log_settings_sheet(bot_id),
                    None
                )
                return
            with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            def on_copy(v=None):
                copy_to_clipboard(content)
                BulletinHelper.show_copied_to_clipboard(self._t('copied'))
            def on_open_ext(v=None):
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                self._open_log_external(bot_id)
            def on_clear(v=None):
                self._confirm_clear_log(bot_id, sheet)
            def on_close(v=None):
                try:
                    sheet.dismiss()
                except Exception:
                    pass
            clear_pill = self._picker_icon_pill(act, 'msg_delete', self._t('clear_log'), on_clear)
            def on_cfg_log(v=None):
                try:
                    sheet.dismiss()
                except Exception:
                    pass
                class _OpenLogCfg(dynamic_proxy(Runnable)):
                    def run(self_r):
                        self._show_log_settings_sheet(bot_id)
                AndroidUtilities.runOnUIThread(_OpenLogCfg(), 140)
            pills = [
                self._picker_icon_pill(act, 'msg_settings', self._t('configure_btn'), on_cfg_log),
                self._picker_icon_pill(act, 'msg_copy', self._t('copy'), on_copy),
                self._picker_icon_pill(act, 'msg_openin', self._t('open_in'), on_open_ext),
                clear_pill,
            ]
            sheet, _, _ = self._info_sheet(
                act, frag,
                self._t('log_file'),
                f"bot_{bot_id}.log",
                body=content[-15000:],
                body_max_height=380,
                pills=pills,
                button_text=self._t('close'),
                on_button=on_close,
                show_scrollbar=True
            )
        except Exception as e:
            self._bot_log(bot_id, "ERROR", f"Open log error: {e}")
            self._show_error_bulletin(self._t('log_open_error'), str(e))

    def _collect_export_media_b64(self, b_copy):
        import base64
        media_b64 = {}
        def _pack_list(arr):
            for fp in (arr or []):
                s = str(fp)
                if s and s not in media_b64 and os.path.exists(s):
                    try:
                        with open(s, "rb") as f:
                            media_b64[s] = {
                                "name": os.path.basename(s) or "file.bin",
                                "b64": base64.b64encode(f.read()).decode("ascii"),
                            }
                    except Exception:
                        pass
        for m in (b_copy.get("messages") or []):
            _pack_list(m.get("rich_photos"))
            _pack_list(m.get("rich_documents"))
        for hlist in (b_copy.get("handlers") or {}).values():
            if isinstance(hlist, list):
                for h in hlist:
                    if isinstance(h, dict):
                        _pack_list(h.get("rich_photos"))
                        _pack_list(h.get("rich_documents"))
        return media_b64

    def _generate_python_export(self, bot, unbind=False, no_b64=False):
        b_copy = json.loads(json.dumps(bot, ensure_ascii=False))
        tok = "YOUR_BOT_TOKEN" if unbind else str(b_copy.get("token") or "")
        hs = b_copy.get("handlers") or {}
        msgs = b_copy.get("messages") or []
        fns = b_copy.get("functions") or []
        media_b64 = {} if no_b64 else self._collect_export_media_b64(b_copy)
        lines = [
            "import json, urllib.request, urllib.error, ssl, time, html, base64, uuid, re",
            "from datetime import datetime",
            "",
            f"TOKEN = {json.dumps(tok)}",
            f"HANDLERS = json.loads({json.dumps(json.dumps(hs, ensure_ascii=False), ensure_ascii=False)})",
            f"MESSAGES = json.loads({json.dumps(json.dumps(msgs, ensure_ascii=False), ensure_ascii=False)})",
            f"FUNCTIONS = json.loads({json.dumps(json.dumps(fns, ensure_ascii=False), ensure_ascii=False)})",
            f"MEDIA_B64 = json.loads({json.dumps(json.dumps(media_b64, ensure_ascii=False), ensure_ascii=False)})",
            "USERS_STATE = {}",
            "",
            "def api(method, payload, timeout=35):",
            "    req = urllib.request.Request(",
            "        f'https://api.telegram.org/bot{TOKEN}/{method}',",
            "        data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),",
            "        headers={'Content-Type': 'application/json', 'Connection': 'close'},",
            "        method='POST'",
            "    )",
            "    with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:",
            "        return json.loads(r.read().decode('utf-8')).get('result')",
            "",
            "def api_multipart(method, fields, files_list, timeout=45):",
            "    boundary = '----BotExp' + uuid.uuid4().hex",
            "    chunks = []",
            "    for k, v in fields.items():",
            "        chunks.append(f'--{boundary}\\r\\nContent-Disposition: form-data; name=\"{k}\"\\r\\n\\r\\n{v}\\r\\n'.encode('utf-8'))",
            "    for field_name, fname, raw_bytes in files_list:",
            "        chunks.append(f'--{boundary}\\r\\nContent-Disposition: form-data; name=\"{field_name}\"; filename=\"{fname}\"\\r\\nContent-Type: application/octet-stream\\r\\n\\r\\n'.encode('utf-8'))",
            "        chunks.append(raw_bytes)",
            "        chunks.append(b'\r\n')",
            "    chunks.append(f'--{boundary}--\r\n'.encode('utf-8'))",
            "    req = urllib.request.Request(",
            "        f'https://api.telegram.org/bot{TOKEN}/{method}',",
            "        data=b''.join(chunks),",
            "        headers={'Content-Type': f'multipart/form-data; boundary={boundary}', 'Connection': 'close'},",
            "        method='POST'",
            "    )",
            "    with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:",
            "        return json.loads(r.read().decode('utf-8')).get('result')",
            "",
            "def get_u(uid):",
            "    return USERS_STATE.setdefault(str(uid), {'states': [], 'vars': {}, 'data': {}, 'blocked': False})",
            "",
            "def get_var(uid, k):",
            "    e = get_u(uid)['vars'].get(str(k))",
            "    if not isinstance(e, dict): return ''",
            "    if e.get('exp', 0) > 0 and time.time() > e['exp']: return ''",
            "    return str(e.get('val', ''))",
            "",
            "def render(text, user, incoming_text=''):",
            "    u = user or {}",
            "    uid = str(u.get('id', ''))",
            "    name = (str(u.get('first_name', '')) + ' ' + str(u.get('last_name', ''))).strip() or uid",
            "    uname = u.get('username') or ''",
            "    out = str(text or '').replace('{id}', uid).replace('{name}', name).replace('{username}', f'@{uname}' if uname else name).replace('{text}', str(incoming_text or ''))",
            "    if '{date}' in out or '{time}' in out:",
            "        dt = datetime.now()",
            "        out = out.replace('{date}', dt.strftime('%d.%m.%Y')).replace('{time}', dt.strftime('%H:%M:%S'))",
            "    ur = get_u(uid)",
            "    out = out.replace('{states}', ', '.join(ur['states']))",
            "    out = re.sub(r'\\{var\\.([^}]+)\\}', lambda m: get_var(uid, m.group(1)), out)",
            "    out = re.sub(r'\\{data\\.([^}]+)\\}', lambda m: str(ur['data'].get(m.group(1), '')), out)",
            "    return out",
            "",
            "def build_markup(btns):",
            "    if not btns: return None",
            "    colors = {'green': 'success', 'red': 'danger', 'accent': 'primary'}",
            "    in_rows, rp_rows = [], []",
            "    for b in btns:",
            "        t = str(b.get('text') or 'Button')",
            "        tp = b.get('type', 'inline')",
            "        sub = b.get('sub_action', 'none' if tp == 'reply' else 'callback')",
            "        v = str(b.get('value') or '')",
            "        st = colors.get(b.get('color', 'default'))",
            "        if tp == 'inline':",
            "            if sub == 'url': btn = {'text': t, 'url': v or 'https://t.me'}",
            "            elif sub == 'webapp': btn = {'text': t, 'web_app': {'url': v or 'https://t.me'}}",
            "            elif sub == 'copy': btn = {'text': t, 'copy_text': {'text': v or t}}",
            "            else: btn = {'text': t, 'callback_data': (v or t)[:64]}",
            "            if st: btn['style'] = st",
            "            if b.get('same_row') and in_rows: in_rows[-1].append(btn)",
            "            else: in_rows.append([btn])",
            "        elif tp == 'reply':",
            "            btn = {'text': t}",
            "            if sub == 'contact': btn['request_contact'] = True",
            "            if st: btn['style'] = st",
            "            if b.get('same_row') and rp_rows: rp_rows[-1].append(btn)",
            "            else: rp_rows.append([btn])",
            "    if in_rows: return {'inline_keyboard': in_rows}",
            "    if rp_rows: return {'keyboard': rp_rows, 'resize_keyboard': True}",
            "    return None",
            "",
            "def resolve_msg(h):",
            "    mid = str((h or {}).get('message_id') or '')",
            "    if mid:",
            "        for m in MESSAGES:",
            "            if str(m.get('id')) == mid: return m",
            "    return h",
            "",
            "def send_handler(chat_id, h, user, incoming_text='', edit_msg_id=None):",
            "    m = resolve_msg(h)",
            "    plain = render(m.get('text'), user, incoming_text)",
            "    src_h = render(m.get('source'), user, incoming_text).strip()",
            "    mk = build_markup(m.get('buttons'))",
            "    photos = [p for p in (m.get('rich_photos') or []) if p in MEDIA_B64]",
            "    docs = [d for d in (m.get('rich_documents') or []) if d in MEDIA_B64]",
            "    if edit_msg_id and (photos or docs):",
            "        try: api('deleteMessage', {'chat_id': chat_id, 'message_id': edit_msg_id})",
            "        except Exception: pass",
            "        edit_msg_id = None",
            "    if photos:",
            "        cap = plain or ''",
            "        if len(photos) == 1:",
            "            ent = MEDIA_B64[photos[0]]",
            "            flds = {'chat_id': str(chat_id), 'caption': cap}",
            "            if mk: flds['reply_markup'] = json.dumps(mk, ensure_ascii=False)",
            "            return api_multipart('sendPhoto', flds, [('photo', ent['name'], base64.b64decode(ent['b64']))])",
            "        m_items, files_l = [], []",
            "        for i, pk in enumerate(photos[:10]):",
            "            ent = MEDIA_B64[pk]",
            "            it = {'type': 'photo', 'media': f'attach://file{i}'}",
            "            if i == 0 and cap: it['caption'] = cap",
            "            m_items.append(it)",
            "            files_l.append((f'file{i}', ent['name'], base64.b64decode(ent['b64'])))",
            "        return api_multipart('sendMediaGroup', {'chat_id': str(chat_id), 'media': json.dumps(m_items, ensure_ascii=False)}, files_l)",
            "    if docs:",
            "        cap = plain or ''",
            "        if len(docs) == 1:",
            "            ent = MEDIA_B64[docs[0]]",
            "            flds = {'chat_id': str(chat_id), 'caption': cap}",
            "            if mk: flds['reply_markup'] = json.dumps(mk, ensure_ascii=False)",
            "            return api_multipart('sendDocument', flds, [('document', ent['name'], base64.b64decode(ent['b64']))])",
            "        m_items, files_l = [], []",
            "        for i, dk in enumerate(docs[:10]):",
            "            ent = MEDIA_B64[dk]",
            "            it = {'type': 'document', 'media': f'attach://file{i}'}",
            "            if i == 0 and cap: it['caption'] = cap",
            "            m_items.append(it)",
            "            files_l.append((f'file{i}', ent['name'], base64.b64decode(ent['b64'])))",
            "        return api_multipart('sendMediaGroup', {'chat_id': str(chat_id), 'media': json.dumps(m_items, ensure_ascii=False)}, files_l)",
            "    if src_h:",
            "        p = {'chat_id': chat_id, 'text': src_h, 'parse_mode': 'HTML'}",
            "        if mk: p['reply_markup'] = mk",
            "        if edit_msg_id: p['message_id'] = edit_msg_id; return api('editMessageText', p)",
            "        return api('sendMessage', p)",
            "    if not plain and not mk: return None",
            "    p = {'chat_id': chat_id, 'text': plain or '...'}",
            "    if mk: p['reply_markup'] = mk",
            "    if edit_msg_id: p['message_id'] = edit_msg_id; return api('editMessageText', p)",
            "    return api('sendMessage', p)",
            "",
            "def run_steps(steps, user, chat_id, msg_id=None, incoming_text=''):",
            "    uid = str((user or {}).get('id', ''))",
            "    ur = get_u(uid)",
            "    for st in (steps or []):",
            "        t = st.get('type')",
            "        if t == 'send_to_user' and chat_id:",
            "            mid = str(st.get('message_id') or '')",
            "            if mid: send_handler(chat_id, {'message_id': mid}, user, incoming_text)",
            "            else:",
            "                tx = render(st.get('text'), user, incoming_text)",
            "                if tx: api('sendMessage', {'chat_id': chat_id, 'text': tx})",
            "        elif t == 'forward_to_id' and chat_id and msg_id:",
            "            _tids = [x.strip() for x in str(st.get('target_id') or '').split(',') if x.strip()]",
            "            if not _tids: _tids = [str(chat_id)]",
            "            for tid in _tids:",
            "                api('forwardMessage', {'chat_id': tid, 'from_chat_id': chat_id, 'message_id': msg_id})",
            "        elif t == 'notify_id':",
            "            mid = str(st.get('message_id') or '')",
            "            _tids = [x.strip() for x in str(st.get('target_id') or '').split(',') if x.strip()]",
            "            if not _tids and chat_id: _tids = [str(chat_id)]",
            "            for tid in _tids:",
            "                if mid: send_handler(tid.strip(), {'message_id': mid}, user, incoming_text)",
            "                else:",
            "                    tx = render(st.get('text'), user, incoming_text)",
            "                    if tx: api('sendMessage', {'chat_id': tid.strip(), 'text': tx})",
            "        elif t == 'add_state':",
            "            s = str(st.get('state') or '').strip()",
            "            if s and s not in ur['states']: ur['states'].append(s)",
            "        elif t == 'remove_state':",
            "            s = str(st.get('state') or '').strip()",
            "            if not s or s == '*': ur['states'] = []",
            "            else: ur['states'] = [x for x in ur['states'] if x != s]",
            "        elif t == 'set_var':",
            "            vn = str(st.get('name') or '').strip()",
            "            if vn:",
            "                ttl = float(st.get('ttl_hours', 12) or 0)",
            "                ur['vars'][vn] = {'val': render(st.get('value'), user, incoming_text), 'exp': time.time() + ttl * 3600 if ttl > 0 else 0}",
            "        elif t == 'delete_var':",
            "            vn = str(st.get('name') or '').strip()",
            "            if not vn or vn == '*': ur['vars'] = {}",
            "            else: ur['vars'].pop(vn, None)",
            "        elif t == 'set_cell':",
            "            cn = str(st.get('column') or '').strip()",
            "            if cn: ur['data'][cn] = render(st.get('value'), user, incoming_text)",
            "        elif t == 'delete_cell':",
            "            ur['data'].pop(str(st.get('column') or '').strip(), None)",
            "        elif t == 'block_user':",
            "            tu = str(st.get('target_id') or '').strip() or uid",
            "            get_u(tu)['blocked'] = (st.get('action', 'block') == 'block')",
            "        elif t == 'delay':",
            "            time.sleep(max(0.0, float(st.get('seconds', 1) or 0)))",
            "        elif t == 'write_log':",
            "            print(f'[{st.get(\"level\", \"INFO\")}]', render(st.get('text'), user, incoming_text))",
            "        elif t == 'if_else':",
            "            ct, ck, cv = st.get('cond_type', 'has_state'), str(st.get('cond_key') or ''), str(st.get('cond_value') or '')",
            "            ok = False",
            "            if ct == 'has_state': ok = cv.strip() in ur['states']",
            "            elif ct == 'not_has_state': ok = cv.strip() not in ur['states']",
            "            elif ct == 'user_id_eq': ok = uid == cv.strip()",
            "            elif ct == 'text_eq': ok = incoming_text == cv",
            "            elif ct == 'text_contains': ok = cv in incoming_text",
            "            else:",
            "                val = get_var(uid, ck) if ct.startswith('var_') else str(ur['data'].get(ck, ''))",
            "                if ct.endswith('_empty'): ok = not val.strip()",
            "                elif ct.endswith('_eq'): ok = val == cv",
            "                elif ct.endswith('_neq'): ok = val != cv",
            "                elif ct.endswith('_contains'): ok = cv in val",
            "            run_steps(st.get('then_steps') if ok else st.get('else_steps'), user, chat_id, msg_id, incoming_text)",
            "        elif t == 'python_code':",
            "            code = str(st.get('code') or '')",
            "            if code.strip():",
            "                exec(code, {'__builtins__': __builtins__}, {'user': user, 'uid': uid, 'chat_id': chat_id, 'text': incoming_text, 'send': lambda tid, tx: api('sendMessage', {'chat_id': str(tid), 'text': str(tx)})})",
            "",
            "def run_handler_fns(h, user, chat_id, msg_id=None, incoming_text=''):",
            "    fmap = {str(f.get('id')): f for f in FUNCTIONS}",
            "    for fid in (h.get('functions') or []):",
            "        fn = fmap.get(str(fid))",
            "        if fn: run_steps(fn.get('steps'), user, chat_id, msg_id, incoming_text)",
            "",
            "def main():",
            "    offset = 0",
            "    while True:",
            "        try:",
            "            upds = api('getUpdates', {'offset': offset, 'timeout': 25}) or []",
            "            for u in upds:",
            "                offset = u['update_id'] + 1",
            "                if 'message' in u and 'text' in u['message']:",
            "                    m = u['message']; txt = m['text']; cid = m['chat']['id']; usr = m.get('from') or {}; mid = m.get('message_id')",
            "                    if get_u(usr.get('id', '')).get('blocked'): continue",
            "                    done = False",
            "                    if txt.startswith('/'):",
            "                        parts = txt.split(None, 1); cmd = parts[0].lstrip('/').split('@')[0]; arg = parts[1].strip() if len(parts) > 1 else ''",
            "                        if cmd == 'start' and arg:",
            "                            for lh in HANDLERS.get('links', []):",
            "                                if str(lh.get('trigger', '')).strip() == arg:",
            "                                    run_handler_fns(lh, usr, cid, mid, txt); send_handler(cid, lh, usr, txt); done = True; break",
            "                        if not done:",
            "                            for ch in HANDLERS.get('commands', []):",
            "                                if str(ch.get('trigger', '')).lstrip('/').strip() == cmd:",
            "                                    run_handler_fns(ch, usr, cid, mid, txt); send_handler(cid, ch, usr, txt); done = True; break",
            "                    if not done:",
            "                        for th in HANDLERS.get('texts', []):",
            "                            if str(th.get('trigger', '')) == txt:",
            "                                run_handler_fns(th, usr, cid, mid, txt); send_handler(cid, th, usr, txt); break",
            "                elif 'callback_query' in u:",
            "                    cb = u['callback_query']; api('answerCallbackQuery', {'callback_query_id': cb['id']})",
            "                    if get_u((cb.get('from') or {}).get('id', '')).get('blocked'): continue",
            "                    for cbh in HANDLERS.get('callbacks', []):",
            "                        if str(cbh.get('trigger', '')) == (cb.get('data') or ''):",
            "                            mc = cb.get('message') or {}",
            "                            run_handler_fns(cbh, cb.get('from') or {}, mc.get('chat', {}).get('id'), mc.get('message_id'), cb.get('data') or '')",
            "                            send_handler(mc['chat']['id'], cbh, cb.get('from') or {}, cb.get('data') or '', mc['message_id'] if cbh.get('replace_message') else None)",
            "                            break",
            "        except Exception as e:",
            "            print('Error:', e); time.sleep(2)",
            "",
            "if PLUGIN_NAME == '__main__':",
            "    main()",
        ]
        return chr(10).join(lines) + chr(10)

    def _generate_js_export(self, bot, unbind=False, no_b64=False):
        b_copy = json.loads(json.dumps(bot, ensure_ascii=False))
        tok = "YOUR_BOT_TOKEN" if unbind else str(b_copy.get("token") or "")
        hs = json.dumps(b_copy.get("handlers") or {}, ensure_ascii=False, indent=2)
        msgs = json.dumps(b_copy.get("messages") or [], ensure_ascii=False, indent=2)
        fns = json.dumps(b_copy.get("functions") or [], ensure_ascii=False, indent=2)
        media_b64 = json.dumps({} if no_b64 else self._collect_export_media_b64(b_copy), ensure_ascii=False)
        lines = [
            f"const TOKEN = {json.dumps(tok)};",
            f"const HANDLERS = {hs};",
            f"const MESSAGES = {msgs};",
            f"const FUNCTIONS = {fns};",
            f"const MEDIA_B64 = {media_b64};",
            "const USERS_STATE = {};",
            "",
            "const api = (m, p) => fetch(`https://api.telegram.org/bot${TOKEN}/${m}`, {",
            "  method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(p)",
            "}).then(r => r.json());",
            "",
            "function b64ToBlob(b64) {",
            "  const bin = atob(b64), arr = new Uint8Array(bin.length);",
            "  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);",
            "  return new Blob([arr], {type: 'application/octet-stream'});",
            "}",
            "",
            "const getU = uid => (USERS_STATE[String(uid)] ||= {states: [], vars: {}, data: {}, blocked: false});",
            "const getVar = (uid, k) => { const e = getU(uid).vars[k]; if (!e || (e.exp > 0 && Date.now()/1000 > e.exp)) return ''; return String(e.val || ''); };",
            "const render = (t, u, inc = '') => {",
            "  const uid = String(u?.id || ''), name = [u?.first_name, u?.last_name].filter(Boolean).join(' ') || uid, un = u?.username ? `@${u.username}` : name;",
            "  const now = new Date(), d = now.toLocaleDateString('ru-RU'), tm = now.toLocaleTimeString('ru-RU'), ur = getU(uid);",
            "  return String(t || '').replaceAll('{id}', uid).replaceAll('{name}', name).replaceAll('{username}', un)",
            "    .replaceAll('{text}', inc).replaceAll('{date}', d).replaceAll('{time}', tm).replaceAll('{states}', ur.states.join(', '))",
            "    .replace(/\\{var\\.([^}]+)\\}/g, (_, k) => getVar(uid, k)).replace(/\\{data\\.([^}]+)\\}/g, (_, k) => String(ur.data[k] || ''));",
            "};",
            "",
            "function buildMarkup(btns) {",
            "  if (!btns?.length) return null;",
            "  const colors = {green: 'success', red: 'danger', accent: 'primary'}, inR = [], rpR = [];",
            "  for (const b of btns) {",
            "    const t = String(b.text || 'Button'), tp = b.type || 'inline', sub = b.sub_action || (tp === 'reply' ? 'none' : 'callback'), v = String(b.value || ''), st = colors[b.color];",
            "    if (tp === 'inline') {",
            "      const btn = sub === 'url' ? {text: t, url: v || 'https://t.me'} : sub === 'webapp' ? {text: t, web_app: {url: v || 'https://t.me'}} : sub === 'copy' ? {text: t, copy_text: {text: v || t}} : {text: t, callback_data: (v || t).slice(0, 64)};",
            "      if (st) btn.style = st;",
            "      if (b.same_row && inR.length) inR[inR.length - 1].push(btn); else inR.push([btn]);",
            "    } else if (tp === 'reply') {",
            "      const btn = {text: t}; if (sub === 'contact') btn.request_contact = true; if (st) btn.style = st;",
            "      if (b.same_row && rpR.length) rpR[rpR.length - 1].push(btn); else rpR.push([btn]);",
            "    }",
            "  }",
            "  return inR.length ? {inline_keyboard: inR} : rpR.length ? {keyboard: rpR, resize_keyboard: true} : null;",
            "}",
            "",
            "const resolveMsg = h => (h?.message_id ? MESSAGES.find(m => String(m.id) === String(h.message_id)) || h : h);",
            "",
            "async function sendHandler(chatId, h, user, inc = '', editMsgId = null) {",
            "  const m = resolveMsg(h), plain = render(m.text, user, inc), src = render(m.source, user, inc).trim(), mk = buildMarkup(m.buttons);",
            "  const photos = (m.rich_photos || []).filter(p => MEDIA_B64[p]), docs = (m.rich_documents || []).filter(d => MEDIA_B64[d]);",
            "  if (editMsgId && (photos.length || docs.length)) { try { await api('deleteMessage', {chat_id: chatId, message_id: editMsgId}); } catch {} editMsgId = null; }",
            "  if (photos.length || docs.length) {",
            "    const isP = photos.length > 0, list = isP ? photos : docs, fd = new FormData();",
            "    fd.append('chat_id', String(chatId));",
            "    if (list.length === 1) {",
            "      const ent = MEDIA_B64[list[0]]; fd.append(isP ? 'photo' : 'document', b64ToBlob(ent.b64), ent.name);",
            "      if (plain) fd.append('caption', plain); if (mk) fd.append('reply_markup', JSON.stringify(mk));",
            "      return fetch(`https://api.telegram.org/bot${TOKEN}/${isP ? 'sendPhoto' : 'sendDocument'}`, {method: 'POST', body: fd}).then(r => r.json());",
            "    }",
            "    const items = list.slice(0, 10).map((k, i) => { const ent = MEDIA_B64[k]; fd.append(`file${i}`, b64ToBlob(ent.b64), ent.name); return {type: isP ? 'photo' : 'document', media: `attach://file${i}`, ...(i === 0 && plain ? {caption: plain} : {})}; });",
            "    fd.append('media', JSON.stringify(items));",
            "    return fetch(`https://api.telegram.org/bot${TOKEN}/sendMediaGroup`, {method: 'POST', body: fd}).then(r => r.json());",
            "  }",
            "  if (src) { const p = {chat_id: chatId, text: src, parse_mode: 'HTML'}; if (mk) p.reply_markup = mk; if (editMsgId) p.message_id = editMsgId; return api(editMsgId ? 'editMessageText' : 'sendMessage', p); }",
            "  if (!plain && !mk) return null;",
            "  const p = {chat_id: chatId, text: plain || '...'}; if (mk) p.reply_markup = mk;",
            "  if (editMsgId) { p.message_id = editMsgId; return api('editMessageText', p); }",
            "  return api('sendMessage', p);",
            "}",
            "",
            "async function runSteps(steps, user, chatId, msgId = null, inc = '') {",
            "  const uid = String(user?.id || ''), ur = getU(uid);",
            "  for (const st of (steps || [])) {",
            "    const t = st.type;",
            "    if (t === 'send_to_user' && chatId) { if (st.message_id) await sendHandler(chatId, {message_id: st.message_id}, user, inc); else { const tx = render(st.text, user, inc); if (tx) await api('sendMessage', {chat_id: chatId, text: tx}); } }",
            "    else if (t === 'forward_to_id' && chatId && msgId) { for (const tid of String(st.target_id || '').split(',')) if (tid.trim()) await api('forwardMessage', {chat_id: tid.trim(), from_chat_id: chatId, message_id: msgId}); }",
            "    else if (t === 'notify_id') { for (const tid of String(st.target_id || '').split(',')) { if (!tid.trim()) continue; if (st.message_id) await sendHandler(tid.trim(), {message_id: st.message_id}, user, inc); else { const tx = render(st.text, user, inc); if (tx) await api('sendMessage', {chat_id: tid.trim(), text: tx}); } } }",
            "    else if (t === 'add_state') { const s = String(st.state || '').trim(); if (s && !ur.states.includes(s)) ur.states.push(s); }",
            "    else if (t === 'remove_state') { const s = String(st.state || '').trim(); ur.states = (!s || s === '*') ? [] : ur.states.filter(x => x !== s); }",
            "    else if (t === 'set_var') { const k = String(st.name || '').trim(); if (k) { const ttl = Number(st.ttl_hours ?? 12); ur.vars[k] = {val: render(st.value, user, inc), exp: ttl > 0 ? Date.now()/1000 + ttl * 3600 : 0}; } }",
            "    else if (t === 'delete_var') { const k = String(st.name || '').trim(); if (!k || k === '*') ur.vars = {}; else delete ur.vars[k]; }",
            "    else if (t === 'set_cell') { const c = String(st.column || '').trim(); if (c) ur.data[c] = render(st.value, user, inc); }",
            "    else if (t === 'delete_cell') { delete ur.data[String(st.column || '').trim()]; }",
            "    else if (t === 'block_user') { getU(String(st.target_id || '').trim() || uid).blocked = (st.action || 'block') === 'block'; }",
            "    else if (t === 'delay') { await new Promise(r => setTimeout(r, Math.max(0, Number(st.seconds || 1) * 1000))); }",
            "    else if (t === 'if_else') { const ct = st.cond_type, ck = String(st.cond_key || ''), cv = String(st.cond_value || ''); let ok = false; if (ct === 'has_state') ok = ur.states.includes(cv.trim()); else if (ct === 'not_has_state') ok = !ur.states.includes(cv.trim()); else if (ct === 'user_id_eq') ok = uid === cv.trim(); else if (ct === 'text_eq') ok = inc === cv; else if (ct === 'text_contains') ok = inc.includes(cv); else { const v = ct.startsWith('var_') ? getVar(uid, ck) : String(ur.data[ck] || ''); if (ct.endsWith('_empty')) ok = !v.trim(); else if (ct.endswith('_eq')) ok = v === cv; else if (ct.endsWith('_neq')) ok = v !== cv; else if (ct.endsWith('_contains')) ok = v.includes(cv); } await runSteps(ok ? st.then_steps : st.else_steps, user, chatId, msgId, inc); }",
            "  }",
            "}",
            "",
            "async function runFns(h, user, chatId, msgId = null, inc = '') {",
            "  for (const fid of (h?.functions || [])) { const fn = FUNCTIONS.find(f => String(f.id) === String(fid)); if (fn) await runSteps(fn.steps, user, chatId, msgId, inc); }",
            "}",
            "",
            "export default {",
            "  async fetch(request) {",
            "    if (request.method !== 'POST') return new Response('OK');",
            "    const u = await request.json();",
            "    if (u.message?.text) {",
            "      const txt = u.message.text, cid = u.message.chat.id, usr = u.message.from, mid = u.message.message_id;",
            "      if (getU(usr?.id || '').blocked) return new Response('OK');",
            "      let sent = false;",
            "      if (txt.startsWith('/')) {",
            "        const [rawC, ...rest] = txt.split(' '), cmd = rawC.replace(/^\\//, '').split('@')[0], arg = rest.join(' ').trim();",
            "        if (cmd === 'start' && arg) { const lh = (HANDLERS.links || []).find(x => String(x.trigger || '').trim() === arg); if (lh) { await runFns(lh, usr, cid, mid, txt); await sendHandler(cid, lh, usr, txt); sent = true; } }",
            "        if (!sent) { const ch = (HANDLERS.commands || []).find(x => String(x.trigger || '').replace(/^\\//, '').trim() === cmd); if (ch) { await runFns(ch, usr, cid, mid, txt); await sendHandler(cid, ch, usr, txt); sent = true; } }",
            "      }",
            "      if (!sent) { const th = (HANDLERS.texts || []).find(x => String(x.trigger || '') === txt); if (th) { await runFns(th, usr, cid, mid, txt); await sendHandler(cid, th, usr, txt); } }",
            "    } else if (u.callback_query) {",
            "      const cb = u.callback_query; await api('answerCallbackQuery', {callback_query_id: cb.id});",
            "      if (!getU(cb.from?.id || '').blocked) {",
            "        const cbh = (HANDLERS.callbacks || []).find(x => String(x.trigger || '') === (cb.data || ''));",
            "        if (cbh && cb.message) { await runFns(cbh, cb.from, cb.message.chat.id, cb.message.message_id, cb.data || ''); await sendHandler(cb.message.chat.id, cbh, cb.from, cb.data || '', cbh.replace_message ? cb.message.message_id : null); }",
            "      }",
            "    }",
            "    return new Response('OK');",
            "  }",
            "};",
        ]
        return chr(10).join(lines) + chr(10)

    def _open_system_file_picker(self, on_file_picked):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                self._show_error_bulletin(self._t('import_error'), "No active activity")
                return False
            REQ_CODE = 9421
            self._pending_sys_file_cb = on_file_picked

            if not getattr(self, "_sys_file_hook_installed", False) or getattr(self, "_sys_file_hook_ref", None) is None:
                plugin_ref = self
                try:
                    on_res_m = self._find_java_method(
                        "org.telegram.ui.LaunchActivity",
                        "onActivityResult",
                        ("int", "int", "android.content.Intent"),
                    )
                    if on_res_m is None:
                        cur_cls = act.getClass()
                        while cur_cls is not None and on_res_m is None:
                            for m in cur_cls.getDeclaredMethods():
                                if str(m.getName()) == "onActivityResult" and len(m.getParameterTypes()) == 3:
                                    on_res_m = m
                                    break
                            cur_cls = cur_cls.getSuperclass()
                    if on_res_m is not None:
                        try:
                            on_res_m.setAccessible(True)
                        except Exception:
                            pass
                        class _SysFileResultHook(MethodHook):
                            def before_hooked_method(self_h, param):
                                try:
                                    req = int(param.args[0])
                                    if req != REQ_CODE and (req & 0xFFFF) != REQ_CODE:
                                        return
                                    res = int(param.args[1])
                                    data = param.args[2]
                                    cb = getattr(plugin_ref, "_pending_sys_file_cb", None)
                                    plugin_ref._pending_sys_file_cb = None
                                    if res != -1 or data is None or data.getData() is None or cb is None:
                                        return
                                    uri = data.getData()
                                    host_act = param.thisObject
                                    fname = f"imported_{uuid.uuid4().hex[:6]}.bin"
                                    try:
                                        OpenableColumns = find_class("android.provider.OpenableColumns")
                                        cur = host_act.getContentResolver().query(uri, None, None, None, None)
                                        if cur is not None:
                                            try:
                                                if cur.moveToFirst():
                                                    idx_n = cur.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                                                    if idx_n >= 0:
                                                        dn = cur.getString(idx_n)
                                                        if dn:
                                                            fname = str(dn)
                                            finally:
                                                cur.close()
                                    except Exception:
                                        pass
                                    out_p = os.path.join(get_cache_dir(), os.path.basename(fname))
                                    ins = host_act.getContentResolver().openInputStream(uri)
                                    if ins is None:
                                        run_on_ui_thread(lambda: plugin_ref._show_error_bulletin(plugin_ref._t('import_error'), "Cannot open file stream"))
                                        return
                                    from java import jbyte
                                    FileOutputStream = find_class("java.io.FileOutputStream")
                                    fos = FileOutputStream(out_p)
                                    try:
                                        buf = jarray(jbyte)(8192)
                                        while True:
                                            n = ins.read(buf)
                                            if n <= 0:
                                                break
                                            fos.write(buf, 0, n)
                                        fos.flush()
                                    finally:
                                        try:
                                            fos.close()
                                        except Exception:
                                            pass
                                        try:
                                            ins.close()
                                        except Exception:
                                            pass
                                    run_on_ui_thread(lambda p=out_p, f=cb: f(p))
                                except Exception as he:
                                    run_on_ui_thread(lambda e=str(he): plugin_ref._show_error_bulletin(plugin_ref._t('import_error'), e))
                        self._sys_file_hook_ref = self.hook_method(on_res_m, _SysFileResultHook())
                        self._sys_file_hook_installed = self._sys_file_hook_ref is not None
                        if not self._sys_file_hook_installed:
                            self._show_error_bulletin(self._t('import_error'), "File picker hook failed")
                            return False
                        try:
                            frag_m = self._find_java_method(
                                "org.telegram.ui.ActionBar.BaseFragment",
                                "onActivityResultFragment",
                                ("int", "int", "android.content.Intent"),
                            )
                            if frag_m is not None:
                                self._sys_file_frag_hook_ref = self.hook_method(frag_m, _SysFileResultHook())
                        except Exception:
                            pass
                        try:
                            act_m = self._find_java_method(
                                "android.app.Activity",
                                "onActivityResult",
                                ("int", "int", "android.content.Intent"),
                            )
                            if act_m is not None and str(act_m) != str(on_res_m):
                                self._sys_file_act_hook_ref = self.hook_method(act_m, _SysFileResultHook())
                        except Exception:
                            pass
                    else:
                        self._show_error_bulletin(self._t('import_error'), "onActivityResult not found")
                        return False
                except Exception as hk_e:
                    self._show_error_bulletin(self._t('import_error'), str(hk_e))
                    return False

            intent = Intent(Intent.ACTION_OPEN_DOCUMENT)
            intent.addCategory(Intent.CATEGORY_OPENABLE)
            intent.setType("*/*")
            try:
                intent.addFlags(int(Intent.FLAG_GRANT_READ_URI_PERMISSION))
            except Exception:
                pass
            act.startActivityForResult(intent, jint(REQ_CODE))
            return True
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))
            return False

    def _open_bot_settings_fragment(self, bot_id=None):
        def _open():
            try:
                frag = get_last_fragment()
                if not frag:
                    return
                plugin = PluginsController.getInstance().plugins.get(str(self.id))
                if plugin:
                    frag.presentFragment(PluginSettingsActivity(plugin))
            except Exception as e:
                pass
        run_on_ui_thread(_open)

    def _enrich_bot_from_token(self, token, bot_id, bot_data):
        tok = self._sanitize_token(token)
        if not tok:
            return
        try:
            me = self._tg_api_get(tok, "getMe", timeout=6)
            if isinstance(me, dict):
                bot_data["tg_id"] = me.get("id") or bot_data.get("tg_id") or 0
                bot_data["name"] = me.get("first_name") or me.get("username") or bot_data.get("name") or "Bot"
                bot_data["username"] = me.get("username") or bot_data.get("username") or ""
                if not bot_data.get("description"):
                    try:
                        d_res = self._tg_api_get(tok, "getMyDescription", timeout=6)
                        desc = (d_res or {}).get("description") or ""
                        if not desc:
                            sd_res = self._tg_api_get(tok, "getMyShortDescription", timeout=6)
                            desc = (sd_res or {}).get("short_description") or ""
                        if desc:
                            bot_data["description"] = desc
                    except Exception:
                        pass
                if not bot_data.get("avatar_path") and me.get("id"):
                    try:
                        bdir = self._get_bot_dir(bot_id)
                        os.makedirs(bdir, exist_ok=True)
                        av_p = self._download_bot_avatar(tok, me.get("id"), bdir)
                        if av_p:
                            bot_data["avatar_path"] = av_p
                    except Exception:
                        pass
        except Exception:
            pass

    def _detect_required_pydantic_core_ver(self, deps_dir):
        try:
            vp = os.path.join(deps_dir, "pydantic", "version.py")
            if os.path.exists(vp):
                with open(vp, "r", encoding="utf-8", errors="replace") as f:
                    vt = f.read()
                m = re.search(r"pydantic-core==([0-9]+\.[0-9]+\.[0-9]+)", vt)
                if m:
                    return m.group(1)
                m2 = re.search(r"__pydantic_core_version__\s*=\s*['\"]([0-9.]+)['\"]", vt)
                if m2:
                    return m2.group(1)
        except Exception:
            pass
        return "2.50.5"

    def _ensure_pydantic_core_shim(self, deps_dir):
        pc_dir = os.path.join(deps_dir, "pydantic_core")
        os.makedirs(pc_dir, exist_ok=True)
        req_ver = self._detect_required_pydantic_core_ver(deps_dir)
        core_schema_py = _elyx_load_asset("bb_pydantic_core_schema.py.txt")
        init_py = _elyx_load_asset("bb_pydantic_core_init.py.txt")
        _pc_ext_py = _elyx_load_asset("bb_pydantic_core_ext.py.txt")
        with open(os.path.join(pc_dir, "core_schema.py"), "w", encoding="utf-8") as f:
            f.write(core_schema_py.strip() + "\n")
        with open(os.path.join(pc_dir, "_pydantic_core.py"), "w", encoding="utf-8") as f:
            f.write(_pc_ext_py.strip() + "\n")
        with open(os.path.join(pc_dir, "__init__.py"), "w", encoding="utf-8") as f:
            f.write(init_py.replace("__REQ_VER__", str(req_ver)).strip() + "\nfrom . import _pydantic_core\n")

    def _install_pure_pydantic_fallback(self):
        import sys, types, json as _json
        from abc import ABCMeta as _ABCMeta
        from typing import (
            Generic as _Generic, TypeVar as _TypeVar, Any as _Any,
            Union as _Union, get_origin as _get_origin, get_args as _get_args
        )
        for mk in list(sys.modules.keys()):
            if mk == "pydantic" or mk.startswith("pydantic."):
                sys.modules.pop(mk, None)

        pyd = types.ModuleType("pydantic")
        pyd.PLUGIN_VERSION = "2.10.0"
        pyd.__path__ = []
        pyd.__file__ = "<pydantic_fallback>"

        class ValidationError(ValueError):
            pass

        class ConfigDict(dict):
            pass

        class AliasChoices:
            def __init__(self, *choices):
                self.choices = choices

        class AliasPath:
            def __init__(self, *path):
                self.path = path

        class FieldInfo:
            def __init__(self, default=..., default_factory=None, alias=None, validation_alias=None, serialization_alias=None, description=None, **kwargs):
                self.default = default
                self.default_factory = default_factory
                self.alias = alias
                self.validation_alias = validation_alias
                self.serialization_alias = serialization_alias
                self.description = description
                self.annotation = None
                self.module = None
                self.extra = kwargs
            def is_required(self):
                return self.default is ... and self.default_factory is None

        def Field(default=..., **kwargs):
            return FieldInfo(default=default, **kwargs)

        def PrivateAttr(default=..., default_factory=None):
            return default_factory() if default_factory is not None else (None if default is ... else default)

        class _BaseModelMeta(_ABCMeta):
            def __new__(mcs, name, bases, namespace, **kwargs):
                cls = super().__new__(mcs, name, bases, namespace)
                fields = {}
                for b in reversed(bases):
                    fields.update(getattr(b, "model_fields", {}))
                mod_name = namespace.get("__module__") or cls.__module__
                ann = namespace.get("__annotations__", {})
                for k, a_val in ann.items():
                    if k.startswith("_"):
                        continue
                    v = namespace.get(k, ...)
                    fi = v if isinstance(v, FieldInfo) else FieldInfo(default=v)
                    fi.annotation = a_val
                    fi.module = mod_name
                    fields[k] = fi
                for k, v in namespace.items():
                    if not k.startswith("_") and isinstance(v, FieldInfo) and k not in fields:
                        fields[k] = v
                cls.model_fields = fields
                cls.__fields__ = fields
                cls._generic_cache = {}
                return cls

        import typing as _typing_mod
        _UnionType = getattr(types, "UnionType", None)
        _Annotated = getattr(_typing_mod, "Annotated", None)
        _Literal = getattr(_typing_mod, "Literal", None)

        def _is_union_origin(orig):
            return orig is _Union or (_UnionType is not None and orig is _UnionType) or str(orig) == "typing.Union"

        def _eval_ann(ann, tv_map=None, mod_name=None):
            fwd = getattr(ann, "__forward_arg__", None)
            if isinstance(fwd, str):
                ann = fwd
            if isinstance(ann, str):
                try:
                    ev_ns = dict(_typing_mod.__dict__)
                    _at = sys.modules.get("aiogram.types")
                    if _at is not None:
                        ev_ns.update(_at.__dict__)
                    _m = sys.modules.get(mod_name) if mod_name else None
                    if _m is not None:
                        ev_ns.update(_m.__dict__)
                    if tv_map:
                        for tv_k, tv_v in tv_map.items():
                            ev_ns[getattr(tv_k, "PLUGIN_NAME", str(tv_k))] = tv_v
                    return eval(ann, ev_ns)
                except Exception:
                    return None
            return ann

        def _unwrap_annotated(ann):
            for _ in range(4):
                orig = _get_origin(ann)
                if _Annotated is not None and orig is _Annotated:
                    args = _get_args(ann)
                    if args:
                        ann = args[0]
                        continue
                break
            return ann

        def _unwrap_opt(ann):
            ann = _unwrap_annotated(ann)
            orig = _get_origin(ann)
            if _is_union_origin(orig):
                args = [a for a in _get_args(ann) if a is not type(None)]
                if len(args) == 1:
                    return _unwrap_annotated(args[0])
            return ann

        def _flatten_union(ann, tv_map=None, mod_name=None):
            ann = _eval_ann(ann, tv_map, mod_name)
            if ann is None:
                return []
            if tv_map and isinstance(ann, _TypeVar):
                ann = tv_map.get(ann, ann)
            ann = _unwrap_annotated(ann)
            orig = _get_origin(ann)
            if _is_union_origin(orig):
                out = []
                for a in _get_args(ann):
                    if a is type(None):
                        continue
                    out.extend(_flatten_union(a, tv_map, mod_name))
                return out
            return [ann]

        def _pick_model_for_dict(candidates, val):
            models = [c for c in candidates if isinstance(c, type) and issubclass(c, BaseModel)]
            if not models:
                return None
            if len(models) == 1:
                return models[0]
            val_keys = set(val.keys())
            best_cls = None
            best_score = None
            for idx, cls in enumerate(models):
                fields = getattr(cls, "model_fields", {}) or {}
                lit_match = 0
                lit_mismatch = 0
                matched_keys = 0
                for fname, fi in fields.items():
                    key_used = None
                    if fname in val_keys:
                        key_used = fname
                    elif fi.alias and fi.alias in val_keys:
                        key_used = fi.alias
                    elif fi.validation_alias and isinstance(fi.validation_alias, str) and fi.validation_alias in val_keys:
                        key_used = fi.validation_alias
                    if key_used is not None:
                        matched_keys += 1
                    f_ann = _unwrap_annotated(fi.annotation)
                    if _Literal is not None and _get_origin(f_ann) is _Literal:
                        lit_vals = _get_args(f_ann)
                        if key_used is not None and val.get(key_used) in lit_vals:
                            lit_match += 1
                        elif key_used is not None:
                            lit_mismatch += 1
                inaccessible_penalty = 0
                if cls.PLUGIN_NAME == "InaccessibleMessage":
                    if val.get("date") != 0 or len(val_keys) > 4:
                        inaccessible_penalty = -1000
                    else:
                        inaccessible_penalty = 100
                score = (inaccessible_penalty, lit_match - lit_mismatch * 5, matched_keys, -idx)
                if best_score is None or score > best_score:
                    best_score = score
                    best_cls = cls
            return best_cls

        def _coerce_val(val, ann, tv_map=None, context=None, mod_name=None):
            if val is None or ann is None:
                return val
            for _ in range(5):
                prev = ann
                ann = _eval_ann(ann, tv_map, mod_name)
                if ann is None:
                    return val
                if tv_map and isinstance(ann, _TypeVar):
                    ann = tv_map.get(ann, ann)
                ann = _unwrap_opt(ann)
                if tv_map and isinstance(ann, _TypeVar):
                    ann = tv_map.get(ann, ann)
                if ann is prev:
                    break
            orig = _get_origin(ann)
            if _is_union_origin(orig):
                u_args = _flatten_union(ann, tv_map, mod_name)
                if len(u_args) == 1:
                    return _coerce_val(val, u_args[0], tv_map, context, mod_name)
                if isinstance(val, dict):
                    best_cls = _pick_model_for_dict(u_args, val)
                    if best_cls is not None:
                        return best_cls.model_validate(val, context=context)
                if isinstance(val, (list, tuple)):
                    for ua in u_args:
                        ua_orig = _get_origin(_unwrap_annotated(ua))
                        if ua_orig in (list, tuple, set):
                            return _coerce_val(val, ua, tv_map, context, mod_name)
                return val
            if orig in (list, tuple, set):
                args = _get_args(ann)
                if args and isinstance(val, (list, tuple)):
                    return [_coerce_val(x, args[0], tv_map, context, mod_name) for x in val]
                return val
            if orig is dict:
                args = _get_args(ann)
                if len(args) == 2 and isinstance(val, dict):
                    return {k: _coerce_val(v, args[1], tv_map, context, mod_name) for k, v in val.items()}
                return val
            if isinstance(ann, type) and issubclass(ann, BaseModel) and isinstance(val, dict):
                return ann.model_validate(val, context=context)
            return val

        _T_BM = _TypeVar("_T_BM")

        class BaseModel(metaclass=_BaseModelMeta):
            model_config = ConfigDict()
            model_fields = {}
            def __init__(self, **data):
                ctx = data.pop("__pyd_ctx__", None)
                tv_map = getattr(self.__class__, "_tv_map", None)
                fields = getattr(self.__class__, "model_fields", {})
                for k, fi in fields.items():
                    val = None
                    found = False
                    if k in data:
                        val = data.pop(k)
                        found = True
                    elif fi.alias and fi.alias in data:
                        val = data.pop(fi.alias)
                        found = True
                    elif fi.validation_alias and isinstance(fi.validation_alias, str) and fi.validation_alias in data:
                        val = data.pop(fi.validation_alias)
                        found = True
                    if not found:
                        if fi.default_factory is not None:
                            val = fi.default_factory()
                        elif fi.default is not ...:
                            val = fi.default
                        else:
                            val = None
                    else:
                        val = _coerce_val(val, fi.annotation, tv_map, ctx, fi.module or self.__class__.__module__)
                    setattr(self, k, val)
                for k, v in data.items():
                    setattr(self, k, v)
                if hasattr(self, "model_post_init"):
                    try:
                        self.model_post_init(ctx)
                    except TypeError:
                        pass
            def __class_getitem__(cls, item):
                key = item if isinstance(item, tuple) else (item,)
                cache = getattr(cls, "_generic_cache", None)
                if cache is not None and key in cache:
                    return cache[key]
                params = getattr(cls, "__parameters__", ()) or ()
                if not params:
                    tvs = []
                    for fi in getattr(cls, "model_fields", {}).values():
                        a = fi.annotation
                        if isinstance(a, _TypeVar) and a not in tvs:
                            tvs.append(a)
                    params = tuple(tvs)
                tv_map = dict(zip(params, key)) if params else {}
                sub = type(f"{cls.PLUGIN_NAME}[{item}]", (cls,), {"_tv_map": tv_map, "__module__": cls.__module__})
                if cache is not None:
                    cache[key] = sub
                return sub
            @classmethod
            def model_validate(cls, obj, context=None, **kwargs):
                if isinstance(obj, cls):
                    return obj
                if isinstance(obj, dict):
                    return cls(__pyd_ctx__=context, **obj)
                if hasattr(obj, "__dict__"):
                    return cls(__pyd_ctx__=context, **{k: v for k, v in obj.__dict__.items() if not k.startswith("_")})
                return cls()
            @classmethod
            def model_validate_json(cls, json_data, context=None, **kwargs):
                return cls.model_validate(_json.loads(json_data), context=context, **kwargs)
            @classmethod
            def model_rebuild(cls, **kwargs):
                return True
            @classmethod
            def update_forward_refs(cls, **kwargs):
                return True
            @classmethod
            def parse_obj(cls, obj):
                return cls.model_validate(obj)
            @classmethod
            def parse_raw(cls, b, **kwargs):
                return cls.model_validate_json(b)
            def model_dump(self, mode="python", exclude_none=False, exclude_unset=False, by_alias=False, **kwargs):
                out = {}
                for k, v in self.__dict__.items():
                    if k.startswith("_"):
                        continue
                    if exclude_none and v is None:
                        continue
                    if isinstance(v, BaseModel):
                        out[k] = v.model_dump(mode=mode, exclude_none=exclude_none, by_alias=by_alias)
                    elif isinstance(v, list):
                        out[k] = [x.model_dump(mode=mode, exclude_none=exclude_none, by_alias=by_alias) if isinstance(x, BaseModel) else x for x in v]
                    else:
                        out[k] = v
                return out
            def model_dump_json(self, **kwargs):
                return _json.dumps(self.model_dump(**kwargs), default=str)
            def dict(self, **kwargs):
                return self.model_dump(**kwargs)
            def json(self, **kwargs):
                return self.model_dump_json(**kwargs)
            def model_copy(self, update=None, deep=False):
                d = self.model_dump()
                if update:
                    d.update(update)
                return self.__class__(**d)
            def copy(self, **kwargs):
                return self.model_copy(**kwargs)
            def __repr__(self):
                args = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items() if not k.startswith("_"))
                return f"{self.__class__.PLUGIN_NAME}({args})"

        def _identity_dec(*args, **kwargs):
            def _wrap(fn):
                return fn
            if args and callable(args[0]) and len(args) == 1 and not kwargs:
                return args[0]
            return _wrap

        class TypeAdapter(_Generic[_T_BM]):
            def __init__(self, type_, **kwargs):
                self.type_ = type_
            def validate_python(self, value, context=None, **kwargs):
                return _coerce_val(value, self.type_, None, context, None)
            def validate_json(self, data, context=None, **kwargs):
                return self.validate_python(_json.loads(data), context=context)
            def dump_python(self, value, **kwargs):
                return value.model_dump() if isinstance(value, BaseModel) else value
            def dump_json(self, value, **kwargs):
                return _json.dumps(self.dump_python(value), default=str).encode("utf-8")

        def create_model(model_name, **field_definitions):
            ns = {"__annotations__": {}}
            for k, v in field_definitions.items():
                if isinstance(v, tuple) and len(v) == 2:
                    ns["__annotations__"][k] = v[0]
                    ns[k] = v[1]
                else:
                    ns["__annotations__"][k] = _Any
                    ns[k] = v
            return _BaseModelMeta(model_name, (BaseModel,), ns)

        class AnyUrl(str):
            pass
        class HttpUrl(AnyUrl):
            pass
        class SecretStr(str):
            def get_secret_value(self):
                return str(self)
        class SecretBytes(bytes):
            def get_secret_value(self):
                return bytes(self)
        class _AnnWrap(_Generic[_T_BM]):
            def __init__(self, *a, **kw): pass

        pyd.BaseModel = BaseModel
        pyd.ConfigDict = ConfigDict
        pyd.Field = Field
        pyd.PrivateAttr = PrivateAttr
        pyd.AliasChoices = AliasChoices
        pyd.AliasPath = AliasPath
        pyd.ValidationError = ValidationError
        pyd.TypeAdapter = TypeAdapter
        pyd.create_model = create_model
        pyd.field_validator = _identity_dec
        pyd.model_validator = _identity_dec
        pyd.validator = _identity_dec
        pyd.root_validator = _identity_dec
        pyd.computed_field = property
        pyd.AnyUrl = AnyUrl
        pyd.HttpUrl = HttpUrl
        pyd.SecretStr = SecretStr
        pyd.SecretBytes = SecretBytes
        pyd.PositiveInt = int
        pyd.NonNegativeInt = int
        pyd.StrictStr = str
        pyd.StrictInt = int
        pyd.StrictBool = bool
        pyd.StrictFloat = float
        pyd.ByteSize = int
        pyd.SkipValidation = _AnnWrap
        pyd.ValidateAs = _AnnWrap
        pyd.InstanceOf = _AnnWrap
        pyd.BeforeValidator = _AnnWrap
        pyd.AfterValidator = _AnnWrap
        pyd.PlainValidator = _AnnWrap
        pyd.WrapValidator = _AnnWrap
        pyd.WithJsonSchema = _AnnWrap
        pyd.GetCoreSchemaHandler = object
        pyd.GetJsonSchemaHandler = object
        pyd.PlainSerializer = _AnnWrap
        pyd.WrapSerializer = _AnnWrap
        pyd.SerializeAsAny = _AnnWrap
        pyd.field_serializer = _identity_dec
        pyd.model_serializer = _identity_dec
        pyd.SerializerFunctionWrapHandler = object
        pyd.SerializationInfo = object
        pyd.FieldSerializationInfo = object
        pyd.ValidationInfo = object
        pyd.FieldValidationInfo = object
        pyd.ModelWrapValidatorHandler = object
        pyd.RootModel = BaseModel
        pyd.PydanticUndefined = None
        pyd.AwareDatetime = str
        pyd.NaiveDatetime = str
        pyd.PastDatetime = str
        pyd.FutureDatetime = str
        pyd.PastDate = str
        pyd.FutureDate = str
        pyd.EmailStr = str
        pyd.NameEmail = str
        pyd.IPvAnyAddress = str
        pyd.IPvAnyInterface = str
        pyd.IPvAnyNetwork = str
        pyd.Json = str
        pyd.DirectoryPath = str
        pyd.FilePath = str
        pyd.PositiveFloat = float
        pyd.NonNegativeFloat = float
        pyd.NegativeInt = int
        pyd.NegativeFloat = float
        pyd.NonPositiveInt = int
        pyd.NonPositiveFloat = float
        pyd.FiniteFloat = float
        pyd.AllowInfNan = _AnnWrap
        pyd.Strict = _AnnWrap
        pyd.constr = lambda *a, **kw: str
        pyd.conint = lambda *a, **kw: int
        pyd.confloat = lambda *a, **kw: float
        pyd.conlist = lambda item_type=None, *a, **kw: list
        pyd.conset = lambda item_type=None, *a, **kw: set

        def _pyd_getattr(name):
            if name.startswith("__") and name.endswith("__"):
                raise AttributeError(name)
            if name.endswith("Error"):
                return type(name, (ValueError,), {})
            if name[:1].isupper():
                return _AnnWrap
            return _identity_dec
        pyd.__getattr__ = _pyd_getattr

        sys.modules["pydantic"] = pyd
        for sub in (
            "main", "fields", "config", "errors", "functional_validators",
            "functional_serializers", "networks", "types", "type_adapter",
            "dataclasses", "aliases", "json_schema", "root_model"
        ):
            sm = types.ModuleType(f"pydantic.{sub}")
            sm.__dict__.update(pyd.__dict__)
            sm.__getattr__ = _pyd_getattr
            sys.modules[f"pydantic.{sub}"] = sm

    def _unpack_media_b64_to_bot(self, bot_id, b_data, media_b64):
        import base64
        if not isinstance(media_b64, dict) or not media_b64:
            return
        mdir = os.path.join(self._get_bot_dir(bot_id), "media")
        os.makedirs(mdir, exist_ok=True)
        path_map = {}
        for old_p, b64_str in media_b64.items():
            try:
                fname = os.path.basename(str(old_p)) or f"{uuid.uuid4().hex[:8]}.bin"
                dest = os.path.join(mdir, fname)
                with open(dest, "wb") as f:
                    f.write(base64.b64decode(b64_str))
                path_map[str(old_p)] = dest
            except Exception:
                pass
        for m in (b_data.get("messages") or []):
            for k in ("rich_photos", "rich_documents"):
                if isinstance(m.get(k), list):
                    m[k] = [path_map.get(str(p), str(p)) for p in m[k]]

    def _import_botbuilder_export_py(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                code = f.read()
            self._import_botbuilder_export_py_code(code, os.path.basename(file_path))
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _import_botbuilder_export_py_code(self, code, filename="bot.py", forced_token=None):
        try:
            import ast
            def _extract_assign(var_name):
                m = re.search(rf"^{var_name}\s*=\s*(.+?)(?=\n[A-Z_]+\s*=|\ndef\s|\nasync\s+def|\Z)", code, re.M | re.S)
                if not m:
                    return None
                raw = m.group(1).strip()
                try:
                    return json.loads(raw)
                except Exception:
                    return ast.literal_eval(raw)
            tok = _extract_assign("TOKEN")
            handlers = _extract_assign("HANDLERS")
            messages = _extract_assign("MESSAGES")
            functions = _extract_assign("FUNCTIONS")
            media_b64 = _extract_assign("MEDIA_B64") or {}
            if handlers is None or messages is None or functions is None:
                self._show_error_bulletin(self._t('import_invalid_format'))
                return
            tok_str = str(forced_token).strip() if forced_token else ("" if (not tok or str(tok) == "YOUR_BOT_TOKEN") else str(tok).strip())
            if not tok_str:
                self._prompt_import_token_dialog(lambda t, c=code, fn=filename: self._import_botbuilder_export_py_code(c, fn, forced_token=t))
                return
            new_id = uuid.uuid4().hex[:10]
            bname = os.path.splitext(os.path.basename(filename))[0].replace("_bot", "") or "Imported Bot"
            uname = ""
            bot_data = {
                "id": new_id,
                "name": bname,
                "username": uname,
                "token": tok_str,
                "handlers": handlers,
                "messages": messages,
                "functions": functions,
                "users": {},
                "user_columns": [],
                "created_at": time.time(),
                "last_started_at": 0,
                "total_active_sec": 0,
            }
            if tok_str:
                self._enrich_bot_from_token(tok_str, new_id, bot_data)
                bname = bot_data.get("name") or bname
            self._unpack_media_b64_to_bot(new_id, bot_data, media_b64)
            bots = self._load_bots()
            bots.append(bot_data)
            self._save_bots(bots)
            self._bot_log(new_id, "INFO", f"Imported Python export: {bname}")
            self._show_import_success_bulletin(new_id, bname)
            self._reload_ui()
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _import_botbuilder_export_js(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                code = f.read()
            self._import_botbuilder_export_js_code(code, os.path.basename(file_path))
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _import_botbuilder_export_js_code(self, code, filename="worker.js", forced_token=None):
        try:
            def _extract_const(var_name):
                m = re.search(rf"^const\s+{var_name}\s*=\s*(.+?);\s*$", code, re.M | re.S)
                if not m:
                    m = re.search(rf"const\s+{var_name}\s*=\s*(\{{[\s\S]*?\}}|\[[\s\S]*?\]|\"[^\"]*\");", code)
                if not m:
                    return None
                return json.loads(m.group(1).strip())
            tok = _extract_const("TOKEN")
            handlers = _extract_const("HANDLERS")
            messages = _extract_const("MESSAGES")
            functions = _extract_const("FUNCTIONS")
            media_b64 = _extract_const("MEDIA_B64") or {}
            if handlers is None or messages is None or functions is None:
                self._show_error_bulletin(self._t('import_invalid_format'))
                return
            tok_str = str(forced_token).strip() if forced_token else ("" if (not tok or str(tok) == "YOUR_BOT_TOKEN") else str(tok).strip())
            if not tok_str:
                self._prompt_import_token_dialog(lambda t, c=code, fn=filename: self._import_botbuilder_export_js_code(c, fn, forced_token=t))
                return
            new_id = uuid.uuid4().hex[:10]
            bname = os.path.splitext(os.path.basename(filename))[0].replace("_worker", "") or "Imported JS Bot"
            uname = ""
            bot_data = {
                "id": new_id,
                "name": bname,
                "username": uname,
                "token": tok_str,
                "handlers": handlers,
                "messages": messages,
                "functions": functions,
                "users": {},
                "user_columns": [],
                "created_at": time.time(),
                "last_started_at": 0,
                "total_active_sec": 0,
            }
            if tok_str:
                self._enrich_bot_from_token(tok_str, new_id, bot_data)
                bname = bot_data.get("name") or bname
            self._unpack_media_b64_to_bot(new_id, bot_data, media_b64)
            bots = self._load_bots()
            bots.append(bot_data)
            self._save_bots(bots)
            self._bot_log(new_id, "INFO", f"Imported JS export: {bname}")
            self._show_import_success_bulletin(new_id, bname)
            self._reload_ui()
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _import_arbitrary_python_bot(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                code = f.read()
            self._import_arbitrary_python_bot_code(code, os.path.basename(file_path))
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _import_arbitrary_python_bot_code(self, code, filename="bot.py", forced_token=None):

        if forced_token is not None:
            token = str(forced_token).strip()
        else:
            tok_m = re.search(r"(\d{5,15}:[A-Za-z0-9_-]{20,65})", code)
            token = tok_m.group(1) if tok_m else ""

        import ast, importlib.util, sys
        imports = set()
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(str(alias.name).split(".")[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.level == 0 and node.module:
                        imports.add(str(node.module).split(".")[0])
        except Exception:
            for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z_][A-Za-z0-9_]*)", code, re.M):
                imports.add(m.group(1))

        stdlib_names = set(getattr(sys, "stdlib_module_names", set())) | set(sys.builtin_module_names) | {
            "os", "sys", "re", "json", "time", "datetime", "math", "random", "sqlite3", "threading",
            "asyncio", "logging", "urllib", "http", "ssl", "uuid", "base64", "hashlib", "hmac",
            "pathlib", "shutil", "tempfile", "io", "csv", "collections", "itertools", "functools",
            "typing", "dataclasses", "enum", "subprocess", "traceback", "copy", "pickle", "struct",
            "socket", "select", "queue", "concurrent", "html", "xml", "zipfile", "gzip", "tarfile",
        }
        pip_map = {
            "telebot": "pyTelegramBotAPI",
            "telegram": "python-telegram-bot",
            "PIL": "Pillow",
            "bs4": "beautifulsoup4",
            "yaml": "PyYAML",
            "dotenv": "python-dotenv",
            "cv2": "opencv-python",
            "Crypto": "pycryptodome",
            "jwt": "PyJWT",
            "dateutil": "python-dateutil",
            "sklearn": "scikit-learn",
            "magic_filter": "magic-filter",
            "pydantic_settings": "pydantic-settings",
            "telethon": "Telethon",
            "pyrogram": "Pyrogram",
            "apscheduler": "APScheduler",
            "sqlalchemy": "SQLAlchemy",
            "discord": "discord.py",
            "attr": "attrs",
        }

        new_id = uuid.uuid4().hex[:10]
        bdir = self._get_bot_dir(new_id)
        sandbox_dir = os.path.join(bdir, "sandbox")
        deps_dir = os.path.join(sandbox_dir, "deps")
        files_dir = os.path.join(sandbox_dir, "files")
        os.makedirs(deps_dir, exist_ok=True)
        os.makedirs(files_dir, exist_ok=True)

        import importlib.machinery as _imp_mach
        storage_bots_prefix = os.path.join(self._get_storage_root(), "bots")
        non_sandbox_paths = [p for p in sys.path if storage_bots_prefix not in str(p)]
        missing_mods = []
        for mod in sorted(imports):
            if not mod or mod in stdlib_names:
                continue
            found_mod = False
            try:
                if _imp_mach.PathFinder.find_spec(mod, non_sandbox_paths) is not None:
                    found_mod = True
            except Exception:
                pass
            if not found_mod and mod not in sys.modules:
                try:
                    old_sp = list(sys.path)
                    sys.path[:] = non_sandbox_paths
                    try:
                        __import__(mod)
                        found_mod = True
                    finally:
                        sys.path[:] = old_sp
                except Exception:
                    pass
            if not found_mod:
                missing_mods.append(mod)

        def _finish_import():
            try:
                with open(os.path.join(sandbox_dir, "bot.py"), "w", encoding="utf-8") as bf:
                    bf.write(code)
                bname = os.path.splitext(os.path.basename(filename))[0] or "Python Bot"
                uname = ""
                bot_data = {
                    "id": new_id,
                    "bot_type": "custom_python",
                    "name": bname,
                    "username": uname,
                    "token": token,
                    "custom_code": code,
                    "sandbox_dir": sandbox_dir,
                    "deps_dir": deps_dir,
                    "files_dir": files_dir,
                    "handlers": {},
                    "messages": [],
                    "functions": [],
                    "users": {},
                    "user_columns": [],
                    "created_at": time.time(),
                    "last_started_at": 0,
                    "total_active_sec": 0,
                }
                enrich_sheet_ref = [None]
                enrich_done_ref = [False]
                def _show_enrich_sheet():
                    try:
                        frag_e = get_last_fragment()
                        act_e = frag_e.getParentActivity() if frag_e else None
                        if not act_e:
                            return
                        dp_e = AndroidUtilities.dp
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
                if token:
                    run_on_ui_thread(_show_enrich_sheet)
                    try:
                        self._enrich_bot_from_token(token, new_id, bot_data)
                    finally:
                        def _close_enrich_sheet():
                            try:
                                enrich_done_ref[0] = True
                                if enrich_sheet_ref[0] is not None:
                                    enrich_sheet_ref[0].dismiss()
                                    enrich_sheet_ref[0] = None
                            except Exception:
                                pass
                        run_on_ui_thread(_close_enrich_sheet)
                bname = bot_data.get("name") or bname
                bots = self._load_bots()
                bots.append(bot_data)
                self._save_bots(bots)
                self._bot_log(new_id, "INFO", f"Imported custom Python bot: {bname}")
                self._show_import_success_bulletin(new_id, bname)
                self._reload_ui()
                self._maybe_start_first_bot_tour(new_id, "custom")
            except Exception as ie:
                self._show_error_bulletin(self._t('import_error'), str(ie))

        if not missing_mods:
            threading.Thread(target=_finish_import, daemon=True).start()
            return

        pkgs = [pip_map.get(m, m) for m in missing_mods]
        loading_sheet_ref = [None]
        term_tv_ref = [None]
        term_sv_ref = [None]
        prog_bar_ref = [None]
        imp_prog_val_ref = [5]
        imp_is_done_ref = [False]
        imp_pills_wrap_ref = [None]
        imp_cur_row_ref = [None]
        imp_act_ref = [None]
        imp_pill_count_ref = [0]
        imp_shown_pills = set()
        log_lines = [f"$ pip install {' '.join(pkgs)}"]
        dl_counter = [0]

        def _imp_add_pill(pkg_lbl):
            lbl = str(pkg_lbl or "").strip()
            if not lbl:
                return
            norm_lbl = re.sub(r"[-_.]+", "-", lbl.split("==")[0].strip().lower())
            if not norm_lbl or norm_lbl in imp_shown_pills:
                return
            imp_shown_pills.add(norm_lbl)
            def _ui_pill():
                try:
                    pw = imp_pills_wrap_ref[0]
                    act_p = imp_act_ref[0]
                    if pw is None or act_p is None:
                        return
                    dp_p = AndroidUtilities.dp
                    MAX_VISIBLE_PILLS = 5
                    total_now = len(imp_shown_pills)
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
                    if imp_pill_count_ref[0] >= MAX_VISIBLE_PILLS:
                        return
                    if imp_pill_count_ref[0] % 3 == 0 or imp_cur_row_ref[0] is None:
                        nr = LinearLayout(act_p)
                        nr.setOrientation(LinearLayout.HORIZONTAL)
                        nr.setGravity(Gravity.CENTER)
                        pw.addView(nr, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 4))
                        imp_cur_row_ref[0] = nr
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
                    imp_cur_row_ref[0].addView(badge, LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 3, 0, 3, 0))
                    imp_pill_count_ref[0] += 1
                except Exception:
                    pass
            run_on_ui_thread(_ui_pill)

        def _append_install_log(line, pct=None):
            log_lines.append(str(line))
            def _ui():
                try:
                    if term_tv_ref[0] is not None:
                        term_tv_ref[0].setText("\n".join(log_lines[-80:]))
                    if term_sv_ref[0] is not None:
                        term_sv_ref[0].post(lambda: term_sv_ref[0].fullScroll(ScrollView.FOCUS_DOWN))
                    if pct is not None:
                        imp_prog_val_ref[0] = int(max(0, min(100, pct)))
                    if pct is not None and prog_bar_ref[0] is not None:
                        val_i = int(max(0, min(100, pct)))
                        try:
                            prog_bar_ref[0].setProgress(jint(val_i), True)
                        except Exception:
                            prog_bar_ref[0].setProgress(jint(val_i))
                except Exception:
                    pass
            run_on_ui_thread(_ui)

        def _show_loading_sheet():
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
                imp_pills_wrap_ref[0] = pills_wrap
                imp_act_ref[0] = act
                imp_cur_row_ref[0] = None
                imp_pill_count_ref[0] = 0
                cur_row = None
                for p_idx, pkg_lbl in enumerate(pkgs):
                    imp_shown_pills.add(re.sub(r"[-_.]+", "-", str(pkg_lbl).split("==")[0].strip().lower()))
                    imp_pill_count_ref[0] += 1
                    if p_idx % 3 == 0:
                        cur_row = LinearLayout(act)
                        cur_row.setOrientation(LinearLayout.HORIZONTAL)
                        cur_row.setGravity(Gravity.CENTER)
                        pills_wrap.addView(cur_row, LayoutHelper.createLinear(-1, -2, Gravity.CENTER, 0, 0, 0, 4))
                    badge = TextView(act)
                    badge.setText(str(pkg_lbl))
                    badge.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                    badge.setTypeface(AndroidUtilities.bold())
                    badge.setPadding(dp(10), dp(4), dp(10), dp(4))
                    try:
                        b_bg = GradientDrawable()
                        b_bg.setShape(GradientDrawable.RECTANGLE)
                        b_bg.setCornerRadius(dp(12))
                        acc_c = Theme.getColor(Theme.key_featuredStickers_addButton)
                        b_bg.setColor((acc_c & 0x00FFFFFF) | 0x26000000)
                        badge.setBackground(b_bg)
                        badge.setTextColor(acc_c)
                    except Exception:
                        pass
                    cur_row.addView(badge, LayoutHelper.createLinear(-2, -2, Gravity.CENTER, 3, 0, 3, 0))
                outer.addView(pills_wrap, LayoutHelper.createLinear(-1, -2, PICKER_PAD_H, 0, PICKER_PAD_H, 8))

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
                R_attr = find_class("android.R$attr")
                if ProgressBarCls is not None and R_attr is not None:
                    pb = ProgressBarCls(act, None, jint(R_attr.progressBarStyleHorizontal))
                    pb.setIndeterminate(False)
                    pb.setMax(jint(100))
                    pb.setProgress(jint(imp_prog_val_ref[0]))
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
                self._attach_bg_dismiss_listener(sh, imp_is_done_ref, lambda: run_on_ui_thread(_show_loading_sheet))
                self._picker_show_animated(sh, outer)
            except Exception:
                pass

        def _close_loading_sheet():
            imp_is_done_ref[0] = True
            def _do():
                try:
                    if loading_sheet_ref[0] is not None:
                        loading_sheet_ref[0].dismiss()
                        loading_sheet_ref[0] = None
                except Exception:
                    pass
            run_on_ui_thread(_do)
        run_on_ui_thread(_show_loading_sheet)

        def _py_ver_ok(req_py):
            if not req_py:
                return True
            cur_v = (sys.version_info.major, sys.version_info.minor, sys.version_info.micro)
            for part in str(req_py).split(","):
                part = part.strip()
                m = re.match(r"^(>=|<=|==|!=|>|<|~=)\s*([0-9]+(?:\.[0-9]+)*)", part)
                if not m:
                    continue
                op, vs = m.group(1), m.group(2)
                vt = tuple(int(x) for x in vs.split("."))
                while len(vt) < 3:
                    vt += (0,)
                if op == ">=" and not (cur_v >= vt): return False
                if op == ">" and not (cur_v > vt): return False
                if op == "<=" and not (cur_v <= vt): return False
                if op == "<" and not (cur_v < vt): return False
                if op == "==" and cur_v[:len(vs.split("."))] != tuple(int(x) for x in vs.split(".")): return False
                if op == "!=" and cur_v[:len(vs.split("."))] == tuple(int(x) for x in vs.split(".")): return False
            return True

        def _detect_android_abis():
            abis = []
            try:
                BuildCls = find_class("android.os.Build")
                if BuildCls is not None:
                    s_abis = getattr(BuildCls, "SUPPORTED_ABIS", None)
                    if s_abis is not None:
                        for a in s_abis:
                            abis.append(str(a).replace("-", "_"))
            except Exception:
                pass
            if not abis:
                try:
                    import platform
                    m = platform.machine().lower()
                    if "aarch64" in m or "arm64" in m:
                        abis = ["arm64_v8a", "armeabi_v7a"]
                    elif "arm" in m:
                        abis = ["armeabi_v7a"]
                    elif "x86_64" in m or "amd64" in m:
                        abis = ["x86_64", "x86"]
                    elif "86" in m:
                        abis = ["x86"]
                except Exception:
                    pass
            return abis or ["arm64_v8a", "armeabi_v7a"]

        def _find_chaquopy_wheel(pkg_norm, ctx_ssl):
            try:
                cp_tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
                abis = _detect_android_abis()
                c_url = f"https://chaquo.com/pypi-13.1/{pkg_norm}/"
                creq = urllib.request.Request(c_url, headers={"User-Agent": "BotBuilder/1.0"})
                with urllib.request.urlopen(creq, timeout=15, context=ctx_ssl) as cresp:
                    html = cresp.read().decode("utf-8", errors="replace")
                whls = re.findall(r'href="([^"]+\.whl)"', html)
                if not whls:
                    return None
                for abi in abis:
                    matched = [w for w in whls if cp_tag in w and abi in w]
                    if matched:
                        return c_url + matched[-1]
                for abi in abis:
                    matched_abi = [w for w in whls if abi in w]
                    if matched_abi:
                        return c_url + matched_abi[-1]
                any_whls = [w for w in whls if "py3-none-any" in w or "none-any" in w]
                if any_whls:
                    return c_url + any_whls[-1]
            except Exception:
                pass
            return None

        def _install_pypi_wheel(pkg_name, visited):
            import urllib.request, ssl, io
            norm = re.sub(r"[-_.]+", "-", pkg_name.strip().lower())
            if not norm or norm in visited:
                return True, ""
            visited.add(norm)
            try:
                ctx_ssl = ssl.create_default_context()
                meta = {}
                whl_url = None
                if not norm.startswith("chaquopy-"):
                    try:
                        req = urllib.request.Request(f"https://pypi.org/pypi/{pkg_name}/json", headers={"User-Agent": "BotBuilder/1.0"})
                        with urllib.request.urlopen(req, timeout=20, context=ctx_ssl) as resp:
                            meta = json.loads(resp.read().decode("utf-8"))
                    except Exception:
                        meta = {}
                urls = meta.get("urls") or []
                info_rp = (meta.get("info") or {}).get("requires_python")
                if urls and _py_ver_ok(info_rp):
                    for u in urls:
                        fn = str(u.get("filename") or "")
                        if fn.endswith("-none-any.whl") and _py_ver_ok(u.get("requires_python")):
                            whl_url = u.get("url")
                            break
                if not whl_url and meta:
                    releases = meta.get("releases") or {}
                    for rel_ver in reversed(list(releases.keys())):
                        for u in (releases.get(rel_ver) or []):
                            fn = str(u.get("filename") or "")
                            if fn.endswith("-none-any.whl") and _py_ver_ok(u.get("requires_python")):
                                whl_url = u.get("url")
                                break
                        if whl_url:
                            break
                if not whl_url:
                    _append_install_log(f"> Checking Chaquopy Android repo for {pkg_name}...", min(95, 10 + dl_counter[0] * 9))
                    whl_url = _find_chaquopy_wheel(norm, ctx_ssl)
                if not whl_url:
                    if norm == "pydantic-core":
                        _append_install_log("> Creating pure-Python pydantic_core shim...", min(95, 10 + dl_counter[0] * 9))
                        self._ensure_pydantic_core_shim(deps_dir)
                        return True, ""
                    return False, f"{pkg_name}: no compatible wheel found (PyPI or Chaquopy)"
                dl_counter[0] += 1
                base_p = min(90, 8 + (dl_counter[0] - 1) * 9)
                _imp_add_pill(pkg_name)
                _append_install_log(f"> Downloading {os.path.basename(whl_url)}...", base_p)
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
                whl_ver = str((meta.get("info") or {}).get("version") or "")
                whl_name = str((meta.get("info") or {}).get("name") or pkg_name)
                whl_files = []
                whl_tops = set()
                with zipfile.ZipFile(io.BytesIO(wbytes), "r") as zf:
                    for zi in zf.infolist():
                        if zi.filename.endswith(".dist-info/METADATA"):
                            try:
                                m_txt = zf.read(zi.filename).decode("utf-8", errors="replace")
                                for ml in m_txt.splitlines():
                                    if ml.startswith("Requires-Dist:"):
                                        whl_reqs.append(ml.split(":", 1)[1].strip())
                                    elif ml.startswith("Version:") and not whl_ver:
                                        whl_ver = ml.split(":", 1)[1].strip()
                                    elif ml.startswith("Name:") and whl_name == pkg_name:
                                        whl_name = ml.split(":", 1)[1].strip()
                            except Exception:
                                pass
                        if zi.filename.endswith("/") or ".dist-info/" in zi.filename or ".data/" in zi.filename:
                            continue
                        dest = _bb_safe_archive_path(deps_dir, zi.filename)
                        os.makedirs(os.path.dirname(dest), exist_ok=True)
                        with open(dest, "wb") as out_f:
                            out_f.write(zf.read(zi.filename))
                        whl_files.append(zi.filename)
                        whl_tops.add(zi.filename.split("/")[0])
                if not whl_ver:
                    _vm = re.search(r"-([0-9]+\.[0-9]+(?:\.[0-9a-zA-Z]+)*)-", os.path.basename(whl_url))
                    if _vm:
                        whl_ver = _vm.group(1)
                try:
                    _man = self._load_deps_manifest(deps_dir)
                    _man[whl_name] = {
                        "name": whl_name,
                        "version": whl_ver,
                        "top_items": sorted(whl_tops),
                        "files": whl_files[:400],
                    }
                    self._save_deps_manifest(deps_dir, _man)
                except Exception:
                    pass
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
                            ok_d, err_d = _install_pypi_wheel(dep_pkg, visited)
                            if not ok_d:
                                return False, err_d
                return True, ""
            except Exception as pe:
                return False, f"{pkg_name}: {pe}"

        def _install_worker():
            try:
                ok = False
                err_msg = ""
                try:
                    import subprocess
                    proc = subprocess.run(
                        [sys.executable, "-m", "pip", "install", "--target", deps_dir, "--no-input", *pkgs],
                        capture_output=True, text=True, timeout=60
                    )
                    if proc.returncode == 0:
                        ok = True
                    else:
                        err_msg = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()[:200]
                except Exception as sub_e:
                    err_msg = str(sub_e)
                if not ok:
                    try:
                        from pip._internal.cli.main import main as pip_main
                        rc = pip_main(["install", "--target", deps_dir, "--no-input", *pkgs])
                        if rc == 0:
                            ok = True
                    except Exception:
                        pass
                if not ok:
                    if deps_dir not in sys.path:
                        sys.path.insert(0, deps_dir)
                    visited = set()
                    all_ok = True
                    total_p = max(1, len(pkgs))
                    for p_i, p_name in enumerate(pkgs):
                        _append_install_log(f"> Resolving {p_name}...", int(15 + (p_i / total_p) * 75))
                        ok_w, err_w = _install_pypi_wheel(p_name, visited)
                        if not ok_w:
                            _append_install_log(f"! Error: {err_w}", 100)
                            all_ok = False
                            err_msg = err_w
                            break
                        _append_install_log(f"+ Installed {p_name}", int(15 + ((p_i + 1) / total_p) * 80))
                    ok = all_ok
                _close_loading_sheet()
                if not ok:
                    try:
                        import shutil as _shutil
                        _shutil.rmtree(sandbox_dir, ignore_errors=True)
                    except Exception:
                        pass
                    self._show_error_bulletin(self._t('pip_install_failed', err=err_msg or ", ".join(pkgs)))
                    return
                if deps_dir not in sys.path:
                    sys.path.insert(0, deps_dir)
                _finish_import()
            except Exception as we:
                _close_loading_sheet()
                self._show_error_bulletin(self._t('import_error'), str(we))

        threading.Thread(target=_install_worker, daemon=True).start()

    def _auto_install_pkg_to_deps(self, mod_or_pkg, deps_dir, bot_id=None, visited=None):
        import urllib.request, ssl, io, importlib.machinery as _imp_mach
        if visited is None:
            visited = set()
        search_path = [deps_dir] + list(sys.path)
        pip_map = {
            "telebot": "pyTelegramBotAPI",
            "telegram": "python-telegram-bot",
            "PIL": "Pillow",
            "bs4": "beautifulsoup4",
            "yaml": "PyYAML",
            "dotenv": "python-dotenv",
            "cv2": "opencv-python",
            "Crypto": "pycryptodome",
            "jwt": "PyJWT",
            "dateutil": "python-dateutil",
            "sklearn": "scikit-learn",
            "magic_filter": "magic-filter",
            "pydantic_settings": "pydantic-settings",
            "telethon": "Telethon",
            "pyrogram": "Pyrogram",
            "apscheduler": "APScheduler",
            "sqlalchemy": "SQLAlchemy",
            "discord": "discord.py",
            "attr": "attrs",
        }
        pkg_name = pip_map.get(mod_or_pkg, mod_or_pkg.replace("_", "-"))
        norm = re.sub(r"[-_.]+", "-", pkg_name.strip().lower())
        if not norm or norm in visited:
            return True, ""
        visited.add(norm)
        if norm == "pydantic-core":
            self._ensure_pydantic_core_shim(deps_dir)
            return True, ""

        def _py_ok(req_py):
            if not req_py:
                return True
            cur_v = (sys.version_info.major, sys.version_info.minor, sys.version_info.micro)
            for part in str(req_py).split(","):
                part = part.strip()
                m = re.match(r"^(>=|<=|==|!=|>|<|~=)\s*([0-9]+(?:\.[0-9]+)*)", part)
                if not m:
                    continue
                op, vs = m.group(1), m.group(2)
                vt = tuple(int(x) for x in vs.split("."))
                while len(vt) < 3:
                    vt += (0,)
                if op == ">=" and not (cur_v >= vt): return False
                if op == ">" and not (cur_v > vt): return False
                if op == "<=" and not (cur_v <= vt): return False
                if op == "<" and not (cur_v < vt): return False
            return True

        def _abis():
            abis = []
            try:
                BuildCls = find_class("android.os.Build")
                if BuildCls is not None:
                    s_abis = getattr(BuildCls, "SUPPORTED_ABIS", None)
                    if s_abis is not None:
                        for a in s_abis:
                            abis.append(str(a).replace("-", "_"))
            except Exception:
                pass
            return abis or ["arm64_v8a", "armeabi_v7a"]

        try:
            ctx_ssl = ssl.create_default_context()
            whl_url = None
            meta = {}
            try:
                req = urllib.request.Request(f"https://pypi.org/pypi/{pkg_name}/json", headers={"User-Agent": "BotBuilder/1.0"})
                with urllib.request.urlopen(req, timeout=15, context=ctx_ssl) as resp:
                    meta = json.loads(resp.read().decode("utf-8"))
                info_rp = (meta.get("info") or {}).get("requires_python")
                if _py_ok(info_rp):
                    for u in (meta.get("urls") or []):
                        fn = str(u.get("filename") or "")
                        if fn.endswith("-none-any.whl") and _py_ok(u.get("requires_python")):
                            whl_url = u.get("url")
                            break
                if not whl_url:
                    releases = meta.get("releases") or {}
                    for rel_ver in reversed(list(releases.keys())):
                        for u in (releases.get(rel_ver) or []):
                            fn = str(u.get("filename") or "")
                            if fn.endswith("-none-any.whl") and _py_ok(u.get("requires_python")):
                                whl_url = u.get("url")
                                break
                        if whl_url:
                            break
            except Exception:
                pass

            if not whl_url:
                try:
                    cp_tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
                    c_url = f"https://chaquo.com/pypi-13.1/{norm}/"
                    with urllib.request.urlopen(urllib.request.Request(c_url, headers={"User-Agent": "BotBuilder/1.0"}), timeout=15, context=ctx_ssl) as cr:
                        html = cr.read().decode("utf-8", errors="replace")
                    whls = re.findall(r'href="([^"]+\.whl)"', html)
                    for abi in _abis():
                        matched = [w for w in whls if cp_tag in w and abi in w]
                        if matched:
                            whl_url = c_url + matched[-1]
                            break
                    if not whl_url:
                        for abi in _abis():
                            matched_abi = [w for w in whls if abi in w]
                            if matched_abi:
                                whl_url = c_url + matched_abi[-1]
                                break
                    if not whl_url:
                        any_w = [w for w in whls if "py3-none-any" in w or "none-any" in w]
                        if any_w:
                            whl_url = c_url + any_w[-1]
                except Exception:
                    pass

            if not whl_url:
                sdist_url = None
                for u in (meta.get("urls") or []):
                    fn = str(u.get("filename") or "")
                    if fn.endswith(".tar.gz"):
                        sdist_url = u.get("url")
                        break
                if not sdist_url:
                    releases = meta.get("releases") or {}
                    for rel_ver in reversed(list(releases.keys())):
                        for u in (releases.get(rel_ver) or []):
                            fn = str(u.get("filename") or "")
                            if fn.endswith(".tar.gz"):
                                sdist_url = u.get("url")
                                break
                        if sdist_url:
                            break
                if sdist_url:
                    import tarfile
                    with urllib.request.urlopen(urllib.request.Request(sdist_url, headers={"User-Agent": "BotBuilder/1.0"}), timeout=45, context=ctx_ssl) as sr:
                        sbytes = sr.read()
                    mod_dir_name = mod_or_pkg.split(".")[0].strip()
                    alt_dir_name = norm.replace("-", "_")
                    extracted = 0
                    with tarfile.open(fileobj=io.BytesIO(sbytes), mode="r:gz") as tf:
                        for ti in tf.getmembers():
                            if not ti.isfile():
                                continue
                            parts = ti.name.replace("\\", "/").split("/")
                            if len(parts) < 2:
                                continue
                            rel_parts = parts[1:]
                            if rel_parts[0] == "src" and len(rel_parts) >= 2:
                                rel_parts = rel_parts[1:]
                            top = rel_parts[0]
                            if top not in (mod_dir_name, alt_dir_name) and not (len(rel_parts) == 1 and top in (f"{mod_dir_name}.py", f"{alt_dir_name}.py")):
                                continue
                            if any(p in ("tests", "test", "__pycache__") for p in rel_parts):
                                continue
                            if not ti.name.endswith((".py", ".pyi", ".typed")):
                                continue
                            dest = os.path.join(deps_dir, *rel_parts)
                            os.makedirs(os.path.dirname(dest), exist_ok=True)
                            f_src = tf.extractfile(ti)
                            if f_src is not None:
                                with open(dest, "wb") as out_f:
                                    out_f.write(f_src.read())
                                extracted += 1
                    if extracted > 0:
                        env_marker = os.path.join(deps_dir, ".bb_child_env.json")
                        try:
                            child_env = {}
                            if os.path.isfile(env_marker):
                                with open(env_marker, "r", encoding="utf-8") as env_file:
                                    child_env = json.load(env_file) or {}
                            for env_k in ("MULTIDICT_NO_EXTENSIONS", "YARL_NO_EXTENSIONS", "FROZENLIST_NO_EXTENSIONS", "PROPCACHE_NO_EXTENSIONS", "AIOHTTP_NO_EXTENSIONS"):
                                child_env[env_k] = "1"
                            with open(env_marker + ".tmp", "w", encoding="utf-8") as env_file:
                                json.dump(child_env, env_file)
                            os.replace(env_marker + ".tmp", env_marker)
                        except Exception:
                            pass
                        try:
                            import importlib
                            importlib.invalidate_caches()
                        except Exception:
                            pass
                        if bot_id:
                            self._bot_log(bot_id, "INFO", f"Installed pure-Python sdist for {pkg_name} ({extracted} files)")
                        reqs = (meta.get("info") or {}).get("requires_dist") or []
                        for r in reqs:
                            rs = str(r or "")
                            if "extra ==" in rs or "extra==" in rs:
                                continue
                            if ";" in rs:
                                mk = rs.split(";", 1)[1].lower()
                                if ("win32" in mk or "darwin" in mk or "windows" in mk or "macos" in mk) and "not in" not in mk and "!=" not in mk:
                                    continue
                                if "python_version" in mk and "<" in mk and ("3.8" in mk or "3.9" in mk):
                                    continue
                            dep_pkg = re.split(r"[<>=!~;\[\s]", rs.strip())[0].strip()
                            if dep_pkg:
                                dep_mod = dep_pkg.replace("-", "_")
                                if not (os.path.isdir(os.path.join(deps_dir, dep_mod)) or os.path.isfile(os.path.join(deps_dir, f"{dep_mod}.py"))):
                                    if _imp_mach.PathFinder.find_spec(dep_mod, search_path) is None:
                                        self._auto_install_pkg_to_deps(dep_pkg, deps_dir, bot_id=bot_id, visited=visited)
                        return True, ""
                return False, f"No compatible wheel for {pkg_name}"

            with urllib.request.urlopen(urllib.request.Request(whl_url, headers={"User-Agent": "BotBuilder/1.0"}), timeout=45, context=ctx_ssl) as wr:
                wbytes = wr.read()
            whl_reqs = []
            with zipfile.ZipFile(io.BytesIO(wbytes), "r") as zf:
                for zi in zf.infolist():
                    if zi.filename.endswith(".dist-info/METADATA"):
                        try:
                            for ml in zf.read(zi.filename).decode("utf-8", errors="replace").splitlines():
                                if ml.startswith("Requires-Dist:"):
                                    whl_reqs.append(ml.split(":", 1)[1].strip())
                        except Exception:
                            pass
                    if zi.filename.endswith("/") or ".dist-info/" in zi.filename or ".data/" in zi.filename:
                        continue
                    dest = _bb_safe_archive_path(deps_dir, zi.filename)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with open(dest, "wb") as out_f:
                        out_f.write(zf.read(zi.filename))
            try:
                import importlib
                importlib.invalidate_caches()
            except Exception:
                pass
            if bot_id:
                self._bot_log(bot_id, "INFO", f"Installed {os.path.basename(whl_url)}")
            reqs = whl_reqs or ((meta.get("info") or {}).get("requires_dist") or [])
            for r in reqs:
                rs = str(r or "")
                if "extra ==" in rs or "extra==" in rs:
                    continue
                if ";" in rs:
                    mk = rs.split(";", 1)[1].lower()
                    if ("win32" in mk or "darwin" in mk or "windows" in mk or "macos" in mk) and "not in" not in mk and "!=" not in mk:
                        continue
                    if "python_version" in mk and "<" in mk and ("3.8" in mk or "3.9" in mk):
                        continue
                dep_pkg = re.split(r"[<>=!~;\[\s]", rs.strip())[0].strip()
                if dep_pkg:
                    dep_mod = dep_pkg.replace("-", "_")
                    if not (os.path.isdir(os.path.join(deps_dir, dep_mod)) or os.path.isfile(os.path.join(deps_dir, f"{dep_mod}.py"))):
                        if _imp_mach.PathFinder.find_spec(dep_mod, search_path) is None:
                            self._auto_install_pkg_to_deps(dep_pkg, deps_dir, bot_id=bot_id, visited=visited)
            return True, ""
        except Exception as ae:
            return False, str(ae)

    def _run_custom_python_bot(self, bot_id, runner):
        import sys, subprocess, queue, uuid, inspect, textwrap, signal

        proc = None
        worker_path = None
        config_path = None
        blocked_path = None
        try:
            bot_cfg = self._get_bot(bot_id)
            if not bot_cfg:
                runner["running"] = False
                return

            code = str(bot_cfg.get("custom_code") or "")
            sandbox_dir = bot_cfg.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
            deps_dir = bot_cfg.get("deps_dir") or os.path.join(sandbox_dir, "deps")
            files_dir = bot_cfg.get("files_dir") or os.path.join(sandbox_dir, "files")
            os.makedirs(sandbox_dir, exist_ok=True)
            os.makedirs(deps_dir, exist_ok=True)
            os.makedirs(files_dir, exist_ok=True)

            code_path = os.path.join(sandbox_dir, "bot.py")
            with open(code_path, "w", encoding="utf-8") as code_file:
                code_file.write(code)

            runtime_dir = os.path.join(self._get_storage_root(), "_runtime")
            os.makedirs(runtime_dir, exist_ok=True)
            runtime_key = uuid.uuid4().hex
            worker_path = os.path.join(runtime_dir, f"{runtime_key}.worker.py")
            config_path = os.path.join(runtime_dir, f"{runtime_key}.json")
            blocked_path = os.path.join(runtime_dir, f"{runtime_key}.blocked.json")
            with open(worker_path, "w", encoding="utf-8") as worker_file:
                worker_file.write(_BB_CUSTOM_WORKER_SOURCE)
            try:
                pc_init = os.path.join(deps_dir, "pydantic_core", "__init__.py")
                if os.path.isdir(os.path.join(deps_dir, "pydantic")) or os.path.isdir(os.path.join(deps_dir, "pydantic_core")):
                    needs_shim = not os.path.exists(pc_init)
                    req_ver = self._detect_required_pydantic_core_ver(deps_dir)
                    if not needs_shim:
                        with open(pc_init, "r", encoding="utf-8", errors="replace") as pc_file:
                            pc_source = pc_file.read()
                        needs_shim = (f'"{req_ver}"' not in pc_source) or ("_SHIM_REV = 8" not in pc_source)
                    if needs_shim:
                        self._ensure_pydantic_core_shim(deps_dir)
            except Exception as shim_error:
                self._bot_log(bot_id, "WARN", f"Pydantic compatibility shim preparation failed: {shim_error}")
            fallback_source = None
            try:
                source_text = textwrap.dedent(inspect.getsource(type(self)._install_pure_pydantic_fallback))
                source_text = re.sub(
                    r"^def _install_pure_pydantic_fallback\(self\):",
                    "def _bb_install_pydantic_fallback():",
                    source_text,
                    count=1,
                    flags=re.M,
                )
                if source_text.startswith("def _bb_install_pydantic_fallback():"):
                    fallback_source = source_text
            except Exception:
                fallback_source = None

            last_blocked = None
            def _sync_blocked_users(force=False):
                nonlocal last_blocked
                current_bot = self._get_bot(bot_id) or {}
                users = current_bot.get("users") or {}
                blocked = sorted({
                    str((user or {}).get("id") or key)
                    for key, user in users.items()
                    if isinstance(user, dict) and user.get("blocked")
                })
                signature = tuple(blocked)
                if force or signature != last_blocked:
                    temp_path = blocked_path + ".tmp"
                    with open(temp_path, "w", encoding="utf-8") as blocked_file:
                        json.dump(blocked, blocked_file, ensure_ascii=False)
                    os.replace(temp_path, blocked_path)
                    last_blocked = signature

            _sync_blocked_users(True)
            config = {
                "sandbox_dir": sandbox_dir,
                "deps_dir": deps_dir,
                "files_dir": files_dir,
                "code_path": code_path,
                "blocked_path": blocked_path,
                "sys_path": [p for p in list(sys.path) if isinstance(p, str) and p],
                "pydantic_fallback_source": fallback_source,
            }
            with open(config_path, "w", encoding="utf-8") as config_file:
                json.dump(config, config_file, ensure_ascii=False)
            python_candidates = []
            python_exe = None
            expected_version = f"{sys.version_info.major}.{sys.version_info.minor}"
            for candidate in (getattr(sys, "executable", None), getattr(sys, "_base_executable", None)):
                if candidate and candidate not in python_candidates:
                    python_candidates.append(candidate)
            try:
                import shutil as _bb_shutil
                for executable_name in (f"python{expected_version}", "python3", "python"):
                    candidate = _bb_shutil.which(executable_name)
                    if candidate and candidate not in python_candidates:
                        python_candidates.append(candidate)
            except Exception:
                pass
            for candidate in python_candidates:
                probe = None
                try:
                    if not os.path.isfile(candidate) or not os.access(candidate, os.X_OK):
                        continue
                    probe = subprocess.Popen(
                        [candidate, "-c", "import sys; print(str(sys.version_info.major)+'.'+str(sys.version_info.minor))"],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        universal_newlines=True,
                    )
                    probe_out, _probe_err = probe.communicate(timeout=8)
                    if probe.returncode == 0 and probe_out.strip() == expected_version:
                        python_exe = candidate
                        break
                except Exception:
                    try:
                        if probe is not None and probe.poll() is None:
                            probe.kill()
                    except Exception:
                        pass

            use_fork_fallback = not bool(python_exe)
            if use_fork_fallback and not callable(getattr(os, "fork", None)):
                raise RuntimeError(
                    "This Android Python runtime exposes neither a matching Python executable "
                    "nor POSIX fork(). Process isolation is unavailable; the bot was not run in-process."
                )
            if use_fork_fallback:
                self._bot_log(
                    bot_id, "INFO",
                    "Embedded Python has no standalone executable; using isolated POSIX fork worker."
                )

            env = os.environ.copy()
            env["PYTHONUNBUFFERED"] = "1"
            env["PYTHONIOENCODING"] = "utf-8"
            child_env_marker = os.path.join(deps_dir, ".bb_child_env.json")
            try:
                if os.path.isfile(child_env_marker):
                    with open(child_env_marker, "r", encoding="utf-8") as child_env_file:
                        for env_key, env_value in (json.load(child_env_file) or {}).items():
                            if isinstance(env_key, str) and isinstance(env_value, str):
                                env[env_key] = env_value
            except Exception as child_env_error:
                self._bot_log(bot_id, "WARN", f"Could not load child dependency environment: {child_env_error}")
            max_attempts = 30
            attempted_modules = set()
            last_block_sync = 0.0

            class _BBForkProcess:
                def __init__(self, pid, stdout, command):
                    self.pid = pid
                    self.stdout = stdout
                    self.args = command
                    self.returncode = None

                def poll(self):
                    if self.returncode is not None:
                        return self.returncode
                    try:
                        waited, status = os.waitpid(self.pid, os.WNOHANG)
                    except ChildProcessError:
                        self.returncode = 0
                        return self.returncode
                    except OSError:
                        return None
                    if waited == 0:
                        return None
                    if os.WIFEXITED(status):
                        self.returncode = os.WEXITSTATUS(status)
                    elif os.WIFSIGNALED(status):
                        self.returncode = -os.WTERMSIG(status)
                    else:
                        self.returncode = 1
                    return self.returncode

                def wait(self, timeout=None):
                    deadline = None if timeout is None else time.monotonic() + max(0.0, float(timeout))
                    while True:
                        code = self.poll()
                        if code is not None:
                            return code
                        if deadline is not None and time.monotonic() >= deadline:
                            raise subprocess.TimeoutExpired(self.args, timeout)
                        time.sleep(0.02)

                def terminate(self):
                    if self.poll() is None:
                        os.kill(self.pid, signal.SIGTERM)

                def kill(self):
                    if self.poll() is None:
                        os.kill(self.pid, signal.SIGKILL)

            def _fork_worker(command, work_dir, child_env, event_read_fd, event_write_fd):
                for host_stream in (sys.stdout, sys.stderr, getattr(sys, "__stdout__", None), getattr(sys, "__stderr__", None)):
                    try:
                        if host_stream is not None:
                            host_stream.flush()
                    except Exception:
                        pass
                out_r, out_w = os.pipe()
                ready_r, ready_w = os.pipe()
                try:
                    child_pid = os.fork()
                except BaseException:
                    for fd in (out_r, out_w, ready_r, ready_w):
                        try:
                            os.close(fd)
                        except Exception:
                            pass
                    raise

                if child_pid == 0:
                    exit_code = 1
                    try:
                        os.close(out_r)
                        os.close(ready_r)
                        try:
                            os.setsid()
                            has_process_group = True
                        except Exception:
                            try:
                                os.setpgid(0, 0)
                                has_process_group = True
                            except Exception:
                                has_process_group = False
                        try:
                            os.close(event_read_fd)
                        except Exception:
                            pass
                        os.dup2(out_w, 1)
                        os.dup2(out_w, 2)
                        if out_w not in (1, 2):
                            os.close(out_w)
                        try:
                            null_fd = os.open(os.devnull, os.O_RDONLY)
                            os.dup2(null_fd, 0)
                            if null_fd != 0:
                                os.close(null_fd)
                        except Exception:
                            pass
                        os.environ.clear()
                        os.environ.update(child_env)
                        import io
                        raw_out = os.fdopen(os.dup(1), "w", buffering=1, encoding="utf-8", errors="replace")
                        raw_err = os.fdopen(os.dup(2), "w", buffering=1, encoding="utf-8", errors="replace")
                        sys.__stdout__ = raw_out
                        sys.__stderr__ = raw_err
                        sys.stdout = raw_out
                        sys.stderr = raw_err
                        sys.argv = list(command[1:])
                        try:
                            os.write(ready_w, b"1" if has_process_group else b"0")
                        except Exception:
                            pass
                        try:
                            import runpy
                            runpy.run_path(command[1], run_name="__main__")
                            exit_code = 0
                        except SystemExit as worker_exit:
                            code = worker_exit.code
                            exit_code = code if isinstance(code, int) else (0 if code is None else 1)
                        except BaseException:
                            import traceback as child_traceback
                            child_traceback.print_exc(file=sys.stderr)
                            try:
                                sys.stderr.flush()
                            except Exception:
                                pass
                            exit_code = 1
                    except BaseException:
                        try:
                            import traceback as child_traceback
                            child_traceback.print_exc()
                        except Exception:
                            pass
                        exit_code = 1
                    finally:
                        try:
                            os.close(ready_w)
                        except Exception:
                            pass
                        try:
                            os.close(event_write_fd)
                        except Exception:
                            pass
                    os._exit(int(exit_code) if isinstance(exit_code, int) else 1)
                os.close(out_w)
                os.close(ready_w)
                ready_data = b""
                try:
                    import select
                    readable, _, _ = select.select([ready_r], [], [], 3.0)
                    if readable:
                        ready_data = os.read(ready_r, 1)
                finally:
                    os.close(ready_r)
                stdout_stream = os.fdopen(out_r, "r", encoding="utf-8", errors="replace", buffering=1)
                return _BBForkProcess(child_pid, stdout_stream, command), ready_data == b"1"

            for attempt in range(max_attempts):
                if runner.get("stop_event") and runner["stop_event"].is_set():
                    break

                event_r, event_w = os.pipe()
                attempt_env = env.copy()
                attempt_env["BB_EVENT_FD"] = str(event_w)
                command = ([python_exe, "-u", worker_path, config_path] if python_exe
                           else ["<embedded-python-fork>", worker_path, config_path])
                try:
                    if use_fork_fallback:
                        proc, group_ready = _fork_worker(command, sandbox_dir, attempt_env, event_r, event_w)
                        runner["process_group"] = bool(group_ready)
                    else:
                        spawn_args = {
                            "cwd": sandbox_dir,
                            "env": attempt_env,
                            "stdin": subprocess.DEVNULL,
                            "stdout": subprocess.PIPE,
                            "stderr": subprocess.STDOUT,
                            "universal_newlines": True,
                            "bufsize": 1,
                        }
                        if os.name == "posix":
                            spawn_args["start_new_session"] = True
                        spawn_args["pass_fds"] = (event_w,)
                        proc = subprocess.Popen(command, **spawn_args)
                        runner["process_group"] = bool(os.name == "posix")
                except BaseException:
                    try:
                        os.close(event_r)
                    except Exception:
                        pass
                    raise
                finally:
                    try:
                        os.close(event_w)
                    except Exception:
                        pass
                event_stream = os.fdopen(event_r, "rb", buffering=0)
                runner["process"] = proc
                runner["process_pid"] = getattr(proc, "pid", None)
                output_queue = queue.Queue(maxsize=600)
                event_queue = queue.Queue(maxsize=400)
                reader_done = threading.Event()
                event_reader_done = threading.Event()
                reader_dropped = [0]
                event_dropped = [0]

                def _read_child_output(stream=proc.stdout, out_queue=output_queue, done=reader_done, dropped=reader_dropped):
                    pending = ""
                    try:
                        while True:
                            chunk = stream.readline(4096)
                            if not chunk:
                                break
                            pending += chunk
                            while "\n" in pending:
                                line, pending = pending.split("\n", 1)
                                try:
                                    out_queue.put_nowait(line.rstrip("\r"))
                                except queue.Full:
                                    dropped[0] += 1
                            while len(pending) > 4096:
                                try:
                                    out_queue.put_nowait(pending[:4096] + " [continued]")
                                except queue.Full:
                                    dropped[0] += 1
                                pending = pending[4096:]
                        if pending:
                            try:
                                out_queue.put_nowait(pending)
                            except queue.Full:
                                dropped[0] += 1
                    except Exception:
                        pass
                    finally:
                        done.set()

                def _read_child_events(stream=event_stream, out_queue=event_queue, done=event_reader_done, dropped=event_dropped):
                    try:
                        while True:
                            raw = stream.readline(65537)
                            if not raw:
                                break
                            if not raw.endswith(b"\n") or len(raw) > 65536:
                                dropped[0] += 1
                                continue
                            try:
                                item = json.loads(raw.decode("utf-8", errors="replace"))
                                if isinstance(item, dict):
                                    out_queue.put_nowait(item)
                            except queue.Full:
                                dropped[0] += 1
                            except Exception:
                                dropped[0] += 1
                    except Exception:
                        pass
                    finally:
                        try:
                            stream.close()
                        except Exception:
                            pass
                        done.set()

                threading.Thread(target=_read_child_output, name=f"BB-Log-{bot_id}", daemon=True).start()
                threading.Thread(target=_read_child_events, name=f"BB-Events-{bot_id}", daemon=True).start()
                missing_module = None
                terminate_at = None
                kill_sent = False
                kill_at = None
                child_exit_seen_at = None
                orphan_group_terminate_sent = False
                orphan_group_kill_at = None
                log_window_start = time.time()
                log_count = 0
                suppressed_logs = 0

                while True:
                    now = time.time()
                    if now - last_block_sync >= 0.75:
                        try:
                            _sync_blocked_users()
                        except Exception as sync_error:
                            self._bot_log(bot_id, "WARN", f"Could not refresh blocked-user list: {sync_error}")
                        last_block_sync = now

                    process_status = proc.poll()
                    if process_status is not None and child_exit_seen_at is None:
                        child_exit_seen_at = now
                    descendants_open = not reader_done.is_set() or not event_reader_done.is_set()
                    if (process_status is not None and descendants_open and runner.get("process_group")
                            and child_exit_seen_at is not None and now - child_exit_seen_at >= 0.5
                            and not orphan_group_terminate_sent):
                        try:
                            os.killpg(proc.pid, signal.SIGTERM)
                        except Exception:
                            pass
                        orphan_group_terminate_sent = True
                        orphan_group_kill_at = now
                    if (orphan_group_terminate_sent and descendants_open and runner.get("process_group")
                            and orphan_group_kill_at is not None and now - orphan_group_kill_at >= 1.5):
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except Exception:
                            pass
                        orphan_group_kill_at = None

                    stopping = bool(runner.get("stop_event") and runner["stop_event"].is_set())
                    if stopping and proc.poll() is None and terminate_at is None:
                        try:
                            if runner.get("process_group") and hasattr(os, "killpg"):
                                os.killpg(proc.pid, signal.SIGTERM)
                            else:
                                proc.terminate()
                        except Exception:
                            try:
                                proc.terminate()
                            except Exception:
                                pass
                        terminate_at = now
                    if terminate_at is not None and proc.poll() is None and not kill_sent and now - terminate_at >= 2.0:
                        try:
                            if runner.get("process_group") and hasattr(os, "killpg"):
                                os.killpg(proc.pid, signal.SIGKILL)
                            else:
                                proc.kill()
                        except Exception:
                            try:
                                proc.kill()
                            except Exception:
                                pass
                        kill_sent = True
                        kill_at = now
                    elif kill_sent and proc.poll() is None and kill_at is not None and now - kill_at >= 2.0:
                        self._bot_log(bot_id, "ERROR", "Worker did not exit after terminate/kill request")
                        break
                    while True:
                        try:
                            event = event_queue.get_nowait()
                        except queue.Empty:
                            break
                        if event.get("type") == "missing":
                            missing_module = str(event.get("module") or "").strip()
                        elif event.get("type") == "stat":
                            user = event.get("user")
                            mode = event.get("mode")
                            if isinstance(user, dict):
                                try:
                                    self._record_user_stat(
                                        bot_id,
                                        user,
                                        is_click=(mode == "click"),
                                        is_command=(mode == "command"),
                                    )
                                except Exception as stat_error:
                                    self._bot_log(bot_id, "WARN", f"Could not save user statistic: {stat_error}")
                        elif event.get("type") == "in_msg":
                            try:
                                self._record_custom_bot_chat_message(bot_id, event.get("message"), "in")
                            except Exception:
                                pass
                        elif event.get("type") == "out_msg":
                            try:
                                self._record_custom_bot_chat_message(bot_id, event.get("message"), "out")
                            except Exception:
                                pass
                    try:
                        line = output_queue.get(timeout=0.05)
                    except queue.Empty:
                        line = None
                    if line is not None:
                        if now - log_window_start >= 60:
                            if suppressed_logs:
                                self._bot_log(bot_id, "WARN", f"Suppressed {suppressed_logs} excess custom-bot log lines")
                            log_window_start = now
                            log_count = 0
                            suppressed_logs = 0
                        if log_count < 240:
                            if line.startswith("[ERROR] "):
                                self._bot_log(bot_id, "ERROR", line[8:4000])
                            else:
                                self._bot_log(bot_id, "INFO", line[:4000])
                            log_count += 1
                        else:
                            suppressed_logs += 1
                    if (proc.poll() is not None and reader_done.is_set() and event_reader_done.is_set()
                            and output_queue.empty() and event_queue.empty()):
                        break
                try:
                    return_code = proc.wait(timeout=1)
                except Exception:
                    return_code = proc.poll()
                if proc.poll() is None:
                    self._bot_log(bot_id, "ERROR", "Worker process is still alive after shutdown escalation")
                    break
                runner["process"] = None
                runner["process_pid"] = None
                runner["process_group"] = False
                if reader_dropped[0]:
                    self._bot_log(bot_id, "WARN", f"Dropped {reader_dropped[0]} custom-bot log lines because the output buffer was full")
                if event_dropped[0]:
                    self._bot_log(bot_id, "WARN", f"Dropped {event_dropped[0]} oversized, invalid, or excess internal events")
                if suppressed_logs:
                    self._bot_log(bot_id, "WARN", f"Suppressed {suppressed_logs} excess custom-bot log lines")
                if runner.get("stop_event") and runner["stop_event"].is_set():
                    break
                if missing_module:
                    if missing_module in attempted_modules:
                        self._bot_log(bot_id, "ERROR", f"Dependency retry stopped: module '{missing_module}' is still missing")
                        break
                    attempted_modules.add(missing_module)
                    self._bot_log(bot_id, "INFO", f"Auto-installing missing dependency in isolated bot environment: {missing_module}...")
                    try:
                        lock = getattr(self, "_custom_install_lock", None)
                        if lock is None:
                            lock = threading.RLock()
                            self._custom_install_lock = lock
                        with lock:
                            ok_install, install_error = self._auto_install_pkg_to_deps(missing_module, deps_dir, bot_id=bot_id)
                    except Exception as install_exception:
                        ok_install, install_error = False, str(install_exception)
                    if not ok_install:
                        self._bot_log(bot_id, "ERROR", f"Could not install '{missing_module}': {install_error}")
                        break
                    continue
                if return_code not in (0, None):
                    self._bot_log(bot_id, "ERROR", f"Isolated custom bot process exited with code {return_code}")
                elif return_code == 0:
                    self._bot_log(bot_id, "INFO", "Custom bot process finished")
                break
        except BaseException as error:
            import traceback as traceback_module
            self._bot_log(bot_id, "ERROR", f"Custom bot supervisor error: {error}\n{traceback_module.format_exc()}")
            try:
                self._show_error_bulletin(self._t('bot_error'), str(error))
            except Exception:
                pass
        finally:
            if proc is not None:
                try:
                    if proc.poll() is None:
                        try:
                            if runner.get("process_group") and hasattr(os, "killpg"):
                                os.killpg(proc.pid, signal.SIGTERM)
                            else:
                                proc.terminate()
                        except Exception:
                            proc.terminate()
                        try:
                            proc.wait(timeout=2)
                        except Exception:
                            try:
                                if runner.get("process_group") and hasattr(os, "killpg"):
                                    os.killpg(proc.pid, signal.SIGKILL)
                                else:
                                    proc.kill()
                            except Exception:
                                proc.kill()
                except Exception:
                    pass
            if runner.get("process") is proc:
                runner["process"] = None
                runner["process_pid"] = None
                runner["process_group"] = False
            runner["running"] = False
            if self._runners.get(str(bot_id)) is runner:
                started = runner.get("started_at", 0)
                if started:
                    elapsed = max(0, time.time() - started)
                    try:
                        self._update_bot(bot_id, lambda b: b.update({"total_active_sec": float(b.get("total_active_sec", 0)) + elapsed}))
                    except Exception:
                        pass
                self._runners.pop(str(bot_id), None)
            for temporary_path in (worker_path, config_path, blocked_path, (blocked_path + ".tmp") if blocked_path else None):
                if temporary_path:
                    try:
                        if os.path.exists(temporary_path):
                            os.remove(temporary_path)
                    except Exception:
                        pass
            try:
                self._reload_ui()
            except Exception:
                pass

    def _detect_missing_pkgs_for_code(self, code, deps_dir):
        import ast, sys, importlib.machinery as _imp_mach
        imports = set()
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(str(alias.name).split(".")[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.level == 0 and node.module:
                        imports.add(str(node.module).split(".")[0])
        except Exception:
            for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z_][A-Za-z0-9_]*)", code, re.M):
                imports.add(m.group(1))
        stdlib_names = set(getattr(sys, "stdlib_module_names", set())) | set(sys.builtin_module_names) | {
            "os", "sys", "re", "json", "time", "datetime", "math", "random", "sqlite3", "threading",
            "asyncio", "logging", "urllib", "http", "ssl", "uuid", "base64", "hashlib", "hmac",
            "pathlib", "shutil", "tempfile", "io", "csv", "collections", "itertools", "functools",
            "typing", "dataclasses", "enum", "subprocess", "traceback", "copy", "pickle", "struct",
            "socket", "select", "queue", "concurrent", "html", "xml", "zipfile", "gzip", "tarfile",
        }
        pip_map = {
            "telebot": "pyTelegramBotAPI",
            "telegram": "python-telegram-bot",
            "PIL": "Pillow",
            "bs4": "beautifulsoup4",
            "yaml": "PyYAML",
            "dotenv": "python-dotenv",
            "cv2": "opencv-python",
            "Crypto": "pycryptodome",
            "jwt": "PyJWT",
            "dateutil": "python-dateutil",
            "sklearn": "scikit-learn",
            "magic_filter": "magic-filter",
            "pydantic_settings": "pydantic-settings",
            "telethon": "Telethon",
            "pyrogram": "Pyrogram",
            "apscheduler": "APScheduler",
            "sqlalchemy": "SQLAlchemy",
            "discord": "discord.py",
            "attr": "attrs",
        }
        storage_bots_prefix = os.path.join(self._get_storage_root(), "bots")
        non_sandbox_paths = [p for p in sys.path if storage_bots_prefix not in str(p)]
        search_paths = [deps_dir] + non_sandbox_paths if deps_dir else non_sandbox_paths
        missing = []
        for mod in sorted(imports):
            if not mod or mod in stdlib_names:
                continue
            found = False
            try:
                if deps_dir and (os.path.isdir(os.path.join(deps_dir, mod)) or os.path.isfile(os.path.join(deps_dir, f"{mod}.py"))):
                    found = True
            except Exception:
                pass
            if not found:
                try:
                    if _imp_mach.PathFinder.find_spec(mod, search_paths) is not None:
                        found = True
                except Exception:
                    pass
            if not found and mod not in sys.modules:
                try:
                    old_sp = list(sys.path)
                    sys.path[:] = search_paths
                    try:
                        __import__(mod)
                        found = True
                    finally:
                        sys.path[:] = old_sp
                except Exception:
                    pass
            if not found:
                missing.append(pip_map.get(mod, mod))
        return missing

    def _deps_manifest_path(self, deps_dir):
        return os.path.join(deps_dir, "deps_manifest.json")

    def _load_deps_manifest(self, deps_dir):
        p = self._deps_manifest_path(deps_dir)
        if not os.path.isfile(p):
            return {}
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_deps_manifest(self, deps_dir, manifest):
        try:
            os.makedirs(deps_dir, exist_ok=True)
            with open(self._deps_manifest_path(deps_dir), "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _parse_pkg_spec(self, spec):
        s = str(spec or "").strip()
        if "==" in s:
            name, ver = s.split("==", 1)
            return name.strip(), ver.strip()
        return s, ""

    def _list_bot_libraries(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
        manifest = self._load_deps_manifest(deps_dir)
        libs = {}
        for k, entry in manifest.items():
            if not isinstance(entry, dict):
                continue
            nm = str(entry.get("name") or k).strip()
            if not nm:
                continue
            libs[nm.lower()] = {
                "key": k,
                "name": nm,
                "version": str(entry.get("version") or ""),
                "top_items": list(entry.get("top_items") or []),
                "files": list(entry.get("files") or []),
            }
        if os.path.isdir(deps_dir):
            known_tops = set()
            for info in libs.values():
                for t in info["top_items"]:
                    known_tops.add(t)
                for fp in info["files"]:
                    known_tops.add(fp.split("/")[0].split(os.sep)[0])
            for entry in sorted(os.listdir(deps_dir)):
                if entry in ("__pycache__", "deps_manifest.json") or entry.startswith(".") or entry.endswith(".dist-info") or entry.endswith(".egg-info"):
                    continue
                if entry in known_tops:
                    continue
                full = os.path.join(deps_dir, entry)
                if os.path.isdir(full):
                    nm = entry
                elif entry.endswith(".py"):
                    nm = entry[:-3]
                else:
                    continue
                lk = nm.lower()
                if lk in libs:
                    continue
                guessed_ver = ""
                try:
                    cand_files = []
                    if os.path.isdir(full):
                        for _fn in ("__init__.py", "_version.py", "version.py", "__about__.py"):
                            _fp = os.path.join(full, _fn)
                            if os.path.isfile(_fp):
                                cand_files.append(_fp)
                    elif entry.endswith(".py"):
                        cand_files.append(full)
                    for _fp in cand_files:
                        with open(_fp, "r", encoding="utf-8", errors="ignore") as _vf:
                            _vtxt = _vf.read(8192)
                        _vm = re.search(r"^(?:PLUGIN_VERSION|VERSION)\s*=\s*['\"]([0-9]+\.[0-9][^'\"]{0,24})['\"]", _vtxt, re.M)
                        if _vm:
                            guessed_ver = _vm.group(1).strip()
                            break
                except Exception:
                    pass
                libs[lk] = {
                    "key": nm,
                    "name": nm,
                    "version": guessed_ver,
                    "top_items": [entry],
                    "files": [],
                }
        return sorted(libs.values(), key=lambda x: x["name"].lower())

    def _delete_bot_library(self, bot_id, lib_info):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
        manifest = self._load_deps_manifest(deps_dir)
        removed_paths = set()
        for rel in (lib_info.get("files") or []):
            try:
                p = os.path.join(deps_dir, rel)
                if os.path.isfile(p):
                    os.remove(p)
                    removed_paths.add(p)
            except Exception:
                pass
        for top in (lib_info.get("top_items") or []):
            try:
                p = os.path.join(deps_dir, top)
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                elif os.path.isfile(p):
                    os.remove(p)
            except Exception:
                pass
        nm = str(lib_info.get("name") or "")
        for cand in (nm, nm.replace("-", "_")):
            if not cand:
                continue
            p_dir = os.path.join(deps_dir, cand)
            p_py = os.path.join(deps_dir, f"{cand}.py")
            if os.path.isdir(p_dir):
                shutil.rmtree(p_dir, ignore_errors=True)
            if os.path.isfile(p_py):
                try:
                    os.remove(p_py)
                except Exception:
                    pass
        key_rm = str(lib_info.get("key") or nm)
        for mk in list(manifest.keys()):
            if mk.lower() == key_rm.lower() or mk.lower() == nm.lower():
                manifest.pop(mk, None)
        self._save_deps_manifest(deps_dir, manifest)

    def _attach_bg_dismiss_listener(self, sheet, is_done_ref, on_reopen):
        try:
            DI_ODL = find_class("android.content.DialogInterface$OnDismissListener")
            if DI_ODL is None:
                return
            plugin_ref = self
            class _BgDismissListener(dynamic_proxy(DI_ODL)):
                def onDismiss(self_d, dialog):
                    if not is_done_ref[0]:
                        try:
                            run_on_ui_thread(lambda: BulletinHelper.show_with_button(
                                plugin_ref._t('bg_task_continues'),
                                getattr(R_tg.raw, 'done', 0),
                                plugin_ref._t('open_btn'),
                                on_reopen,
                                None
                            ))
                        except Exception:
                            pass
            sheet.setOnDismissListener(_BgDismissListener())
        except Exception:
            pass

    def _check_lib_update(self, bot_id, lib_info):
        nm = lib_info["name"]
        cur_ver = lib_info.get("version") or ""
        bot = self._get_bot(bot_id)
        if not bot:
            return
        sb_dir = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
        deps_dir = bot.get("deps_dir") or os.path.join(sb_dir, "deps")
        run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('lib_checking_update', name=nm)))

        def _worker():
            import urllib.request, ssl
            try:
                ctx_ssl = ssl.create_default_context()
                req = urllib.request.Request(f"https://pypi.org/pypi/{nm}/json", headers={"User-Agent": "BotBuilder/1.0"})
                with urllib.request.urlopen(req, timeout=15, context=ctx_ssl) as resp:
                    meta = json.loads(resp.read().decode("utf-8"))
                latest = str((meta.get("info") or {}).get("version") or "").strip()
                if not latest:
                    raise RuntimeError("Empty version")
                if cur_ver and cur_ver == latest:
                    run_on_ui_thread(lambda: BulletinHelper.show_success(self._t('lib_up_to_date', name=nm, ver=latest)))
                else:
                    def _prompt():
                        frag = get_last_fragment()
                        act = frag.getParentActivity() if frag else None
                        if not act:
                            return
                        dp = AndroidUtilities.dp
                        update_btn_text = self._t('lib_update_btn')
                        sheet, outer, _ = self._picker_sheet_container(
                            act, frag,
                            nm,
                            self._t('lib_update_available', name=nm, ver=latest),
                            None,
                            True,
                        )
                        ver_row = LinearLayout(act)
                        ver_row.setOrientation(LinearLayout.HORIZONTAL)
                        ver_row.setGravity(Gravity.CENTER)
                        ver_row.setPadding(dp(16), dp(14), dp(16), dp(14))
                        try:
                            ver_row.setBackground(Theme.createRoundRectDrawable(dp(14), Theme.getColor(Theme.key_windowBackgroundGray)))
                        except Exception:
                            pass
                        if cur_ver:
                            old_tv = TextView(act)
                            old_tv.setText(str(cur_ver))
                            old_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
                            try:
                                old_tv.setTextColor(Theme.getColor(Theme.key_dialogTextGray3))
                            except Exception:
                                pass
                            try:
                                PaintCls = find_class("android.graphics.Paint")
                                old_tv.setPaintFlags(int(old_tv.getPaintFlags()) | int(PaintCls.STRIKE_THRU_TEXT_FLAG))
                            except Exception:
                                pass
                            ver_row.addView(old_tv, LayoutHelper.createLinear(-2, -2))
                            arrow_tv = TextView(act)
                            arrow_tv.setText("  →  ")
                            arrow_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
                            try:
                                arrow_tv.setTextColor(Theme.getColor(Theme.key_dialogTextGray3))
                            except Exception:
                                pass
                            ver_row.addView(arrow_tv, LayoutHelper.createLinear(-2, -2))
                        new_tv = TextView(act)
                        new_tv.setText(str(latest))
                        new_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
                        try:
                            new_tv.setTypeface(AndroidUtilities.getTypeface("fonts/rmedium.ttf"))
                        except Exception:
                            pass
                        try:
                            new_tv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton))
                        except Exception:
                            pass
                        ver_row.addView(new_tv, LayoutHelper.createLinear(-2, -2))
                        outer.addView(ver_row, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, 10, PICKER_BUTTON_PAD_H, 6))

                        def _on_update(v=None):
                            try:
                                sheet.dismiss()
                            except Exception:
                                pass
                            self._install_packages_with_sheet(
                                [f"{nm}=={latest}"],
                                deps_dir,
                                bot_id=bot_id,
                                on_done=lambda v: (
                                    BulletinHelper.show_success(self._t('lib_version_updated', name=nm, ver=v or latest)),
                                    self._reload_ui()
                                )
                            )
                        outer.addView(
                            self._picker_button(act, update_btn_text, _on_update),
                            LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
                        )
                        self._picker_show_animated(sheet, outer)
                    run_on_ui_thread(_prompt)
            except Exception as ue:
                run_on_ui_thread(lambda e=str(ue): BulletinHelper.show_error(self._t('lib_update_error', name=nm, error=e[:120])))

        threading.Thread(target=_worker, daemon=True).start()

    def _check_all_lib_updates(self, bot_id, deps_dir):
        libs = self._list_bot_libraries(bot_id)
        if not libs:
            return
        checking_msg = self._t('lib_checking_all_updates')
        run_on_ui_thread(lambda: BulletinHelper.show_info(checking_msg))

        def _worker():
            import urllib.request, ssl
            from concurrent.futures import ThreadPoolExecutor, as_completed
            ctx_ssl = ssl.create_default_context()
            updates = []
            errors = 0

            def _fetch_one(li):
                nm = li.get("name") or ""
                cur_ver = li.get("version") or ""
                if not nm:
                    return (None, None, None, False)
                try:
                    req = urllib.request.Request(
                        f"https://pypi.org/pypi/{nm}/json",
                        headers={"User-Agent": "BotBuilder/1.0"}
                    )
                    with urllib.request.urlopen(req, timeout=6, context=ctx_ssl) as resp:
                        meta = json.loads(resp.read().decode("utf-8"))
                    latest = str((meta.get("info") or {}).get("version") or "").strip()
                    if latest and cur_ver != latest:
                        return (nm, cur_ver, latest, False)
                    return (None, None, None, False)
                except Exception:
                    return (None, None, None, True)

            max_w = min(8, max(1, len(libs)))
            with ThreadPoolExecutor(max_workers=max_w) as pool:
                futs = [pool.submit(_fetch_one, li) for li in libs]
                for fut in as_completed(futs):
                    nm, cur_ver, latest, is_err = fut.result()
                    if is_err:
                        errors += 1
                    elif nm:
                        updates.append((nm, cur_ver, latest))
            updates.sort(key=lambda x: x[0].lower())
            if not updates:
                if errors and errors == len(libs):
                    err_msg = self._t('lib_check_all_error')
                    run_on_ui_thread(lambda: BulletinHelper.show_error(err_msg))
                else:
                    ok_msg = self._t('lib_all_up_to_date')
                    run_on_ui_thread(lambda: BulletinHelper.show_success(ok_msg))
                return

            def _prompt():
                frag = get_last_fragment()
                act = frag.getParentActivity() if frag else None
                if not act:
                    return
                dp = AndroidUtilities.dp
                title = self._t('lib_updates_available_title')
                sel_label = self._t('lib_selected_label')
                select_all_label = self._t('lib_select_all_label')
                btn_txt = self._t('lib_update_btn')
                sheet, outer, subtitle_tv = self._picker_sheet_container(act, frag, title, f"{sel_label} {len(updates)}/{len(updates)}", None, True)
                states = {nm: {"checked": True} for nm, _, _ in updates}
                checkboxes = {}
                toggle_all_checkbox = [None]
                action_button = [None]

                def refresh():
                    total = len(states)
                    count = sum(1 for st in states.values() if st["checked"])
                    subtitle_tv.setText(f"{sel_label} {count}/{total}")
                    try:
                        if toggle_all_checkbox[0] is not None:
                            toggle_all_checkbox[0].setChecked(count == total and total > 0, True)
                    except Exception:
                        pass
                    try:
                        button = action_button[0]
                        if button is not None:
                            enabled = count > 0
                            button.setEnabled(enabled)
                            button.setAlpha(1.0 if enabled else 0.45)
                    except Exception:
                        pass

                items_list = LinearLayout(act)
                items_list.setOrientation(LinearLayout.VERTICAL)
                for i_u, (nm, cur_ver, latest) in enumerate(updates):
                    def on_toggled(value, k=nm):
                        states[k]["checked"] = bool(value)
                        refresh()
                    sub_ver = f"{cur_ver} → {latest}" if cur_ver else str(latest)
                    row, checkbox = self._picker_row(act, str(i_u + 1), str(nm), True, on_toggled, subtitle=sub_ver)
                    checkboxes[nm] = checkbox
                    items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8 if i_u < len(updates) - 1 else 0))

                def on_toggle_all(value):
                    for k, st in states.items():
                        st["checked"] = bool(value)
                        cb = checkboxes.get(k)
                        if cb is not None:
                            cb.setChecked(bool(value), True)
                    refresh()

                toggle_all_container, toggle_all_cb = self._picker_pill(act, select_all_label, True, on_toggle_all)
                toggle_all_checkbox[0] = toggle_all_cb
                dark_container, dark_lp = self._picker_scrolled_list(act, items_list, len(updates), row_height_dp=64)
                outer.addView(dark_container, dark_lp)
                options_wrap, center_options_row = self._picker_options_row(act, [toggle_all_container])
                outer.addView(options_wrap, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, dp(6), PICKER_BUTTON_PAD_H, dp(2)))

                def _on_update_sel(v=None):
                    selected = [(nm, cur_ver, latest) for nm, cur_ver, latest in updates if states[nm]["checked"]]
                    if not selected:
                        return
                    try:
                        sheet.dismiss()
                    except Exception:
                        pass
                    specs = [f"{nm}=={latest}" for nm, _, latest in selected]
                    done_msg = self._t('lib_updated_count', count=len(specs))
                    self._install_packages_with_sheet(
                        specs,
                        deps_dir,
                        bot_id=bot_id,
                        on_done=lambda v: (
                            BulletinHelper.show_success(done_msg),
                            self._reload_ui()
                        )
                    )
                btn = self._picker_button(act, btn_txt, _on_update_sel)
                action_button[0] = btn
                outer.addView(btn, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
                refresh()
                self._picker_show_animated(sheet, outer)
                try:
                    options_wrap.post(center_options_row)
                except Exception:
                    pass
            run_on_ui_thread(_prompt)
        threading.Thread(target=_worker, daemon=True).start()

    def _confirm_delete_bot_library(self, bot_id, lib_info):
        nm = lib_info["name"]
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            builder = AlertDialogBuilder(act)
            builder.set_title(self._t('lib_delete_confirm_title'))
            builder.set_message(self._t('lib_delete_confirm_msg', name=nm))
            def _yes(d, w):
                try:
                    d.dismiss()
                except Exception:
                    pass
                bot_cur = self._get_bot(bot_id)
                sb_d = (bot_cur.get("sandbox_dir") if bot_cur else None) or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                deps_d = (bot_cur.get("deps_dir") if bot_cur else None) or os.path.join(sb_d, "deps")
                backup_id = uuid.uuid4().hex[:8]
                backup_dir = os.path.join(sb_d, ".lib_trash", backup_id)
                moved_items = []
                manifest_before = self._load_deps_manifest(deps_d)
                key_rm = str(lib_info.get("key") or nm)
                saved_entries = {}
                for mk, mv in list(manifest_before.items()):
                    if mk.lower() == key_rm.lower() or mk.lower() == nm.lower():
                        saved_entries[mk] = mv
                try:
                    os.makedirs(backup_dir, exist_ok=True)
                    cand_tops = set(lib_info.get("top_items") or [])
                    for rel in (lib_info.get("files") or []):
                        if rel:
                            cand_tops.add(str(rel).split("/")[0].split(os.sep)[0])
                    for cand in (nm, nm.replace("-", "_")):
                        if cand:
                            cand_tops.add(cand)
                            cand_tops.add(f"{cand}.py")
                    for top in cand_tops:
                        if not top or top in (".", "..", "deps_manifest.json"):
                            continue
                        src_p = os.path.join(deps_d, top)
                        if os.path.exists(src_p):
                            dst_p = os.path.join(backup_dir, top)
                            shutil.move(src_p, dst_p)
                            moved_items.append((dst_p, src_p))
                except Exception:
                    pass
                self._delete_bot_library(bot_id, lib_info)
                self._reload_ui()
                restored_flag = [False]
                def _on_undo():
                    if restored_flag[0]:
                        return
                    restored_flag[0] = True
                    try:
                        os.makedirs(deps_d, exist_ok=True)
                        for dst_p, src_p in moved_items:
                            if os.path.exists(dst_p):
                                if os.path.exists(src_p):
                                    if os.path.isdir(src_p):
                                        shutil.rmtree(src_p, ignore_errors=True)
                                    else:
                                        os.remove(src_p)
                                shutil.move(dst_p, src_p)
                        if saved_entries:
                            man_now = self._load_deps_manifest(deps_d)
                            man_now.update(saved_entries)
                            self._save_deps_manifest(deps_d, man_now)
                        shutil.rmtree(backup_dir, ignore_errors=True)
                    except Exception:
                        pass
                    self._reload_ui()
                def _cleanup_backup():
                    time.sleep(15.0)
                    if not restored_flag[0]:
                        try:
                            shutil.rmtree(backup_dir, ignore_errors=True)
                        except Exception:
                            pass
                threading.Thread(target=_cleanup_backup, daemon=True).start()
                run_on_ui_thread(lambda: BulletinHelper.show_with_button(
                    self._t('lib_deleted', name=nm),
                    getattr(R_tg.raw, 'done', 0),
                    self._t('undo'),
                    _on_undo,
                    None
                ))
            builder.set_positive_button(self._t('delete'), _yes)
            builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
            try:
                builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
            except Exception:
                pass
            builder.show()
        except Exception as de:
            self._show_error_bulletin(self._t('import_error'), str(de))

    def _open_change_lib_version(self, bot_id, deps_dir, lib_info):
        nm = lib_info["name"]
        ver = lib_info.get("version") or ""
        def _save_ver(new_ver):
            self._install_packages_with_sheet(
                [f"{nm}=={new_ver}"],
                deps_dir,
                bot_id=bot_id,
                on_done=lambda v: (
                    BulletinHelper.show_success(self._t('lib_version_updated', name=nm, ver=v or new_ver)),
                    self._reload_ui()
                )
            )
        self._show_lib_input_sheet(
            self._t('lib_version_title'),
            self._t('lib_version_hint', name=nm),
            ver,
            "1.0.0",
            self._t('save'),
            'lib_ver_empty_err',
            _save_ver,
        )

    def _confirm_delete_sandbox_folder(self, folder_name, folder_path):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            builder = AlertDialogBuilder(act)
            builder.set_title(self._t('delete_folder'))
            builder.set_message(self._t('delete_folder_confirm', name=folder_name))
            def _yes(d, w):
                try:
                    d.dismiss()
                except Exception:
                    pass
                try:
                    import shutil
                    shutil.rmtree(folder_path, ignore_errors=False)
                    self._reload_ui()
                except Exception as e:
                    self._show_error_bulletin(self._t('import_error'), str(e))
            builder.set_positive_button(self._t('delete'), _yes)
            builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
            try:
                builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
            except Exception:
                pass
            builder.show()
        except Exception as e:
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _confirm_delete_sandbox_file(self, fname, fpath):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_file'))
        builder.set_message(self._t('delete_file_confirm', name=fname))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            try:
                if os.path.exists(fpath):
                    os.remove(fpath)
                self._reload_ui()
            except Exception as e:
                self._show_error_bulletin(self._t('import_error'), str(e))
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _export_bot(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        fmt_idx = [0]
        opt_unbind = [False]
        opt_no_db = [False]
        opt_no_logs = [False]
        opt_files_attached = [False]
        sheet, outer, _ = self._picker_sheet_container(act, frag, self._t('export_title'), bot.get("name") or "")
        items_list = LinearLayout(act)
        items_list.setOrientation(LinearLayout.VERTICAL)
        is_custom_py = (bot.get("bot_type") == "custom_python")
        fmt_labels = [self._t('export_format_cfg'), self._t('export_format_py')] if is_custom_py else [self._t('export_format_cfg'), self._t('export_format_py'), self._t('export_format_js')]
        fmt_cbs = {}
        pill_tok = self._picker_pill(act, self._t('export_no_token'), False, lambda v: opt_unbind.__setitem__(0, bool(v)))[0]
        pill_db = self._picker_pill(act, self._t('export_no_db_pill'), False, lambda v: opt_no_db.__setitem__(0, bool(v)))[0]
        pill_logs = self._picker_pill(act, self._t('export_no_logs_pill'), False, lambda v: opt_no_logs.__setitem__(0, bool(v)))[0]
        pill_files = self._picker_pill(act, self._t('export_files_attached_pill'), False, lambda v: opt_files_attached.__setitem__(0, bool(v)))[0]
        try:
            pill_files.setVisibility(View.GONE)
        except Exception:
            pass
        pills = [pill_tok, pill_db, pill_logs, pill_files]
        options_wrap, center_options_row = self._picker_options_row(act, pills)
        for i, lbl in enumerate(fmt_labels):
            def on_fmt(val, idx=i):
                fmt_idx[0] = idx
                for j, cb in fmt_cbs.items():
                    if cb is not None:
                        cb.setChecked(j == idx, True)
                try:
                    pill_files.setVisibility(View.VISIBLE if idx in (1, 2) else View.GONE)
                    options_wrap.post(center_options_row)
                except Exception:
                    pass
            row, cb = self._picker_row(act, str(i + 1), lbl, i == 0, on_fmt)
            fmt_cbs[i] = cb
            items_list.addView(row, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 8 if i < len(fmt_labels) - 1 else 0))
        dark_c, dark_lp = self._picker_scrolled_list(act, items_list, len(fmt_labels), wrap=True)
        outer.addView(dark_c, dark_lp)
        outer.addView(options_wrap, LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, AndroidUtilities.dp(6), PICKER_BUTTON_PAD_H, AndroidUtilities.dp(2)))
        def on_do_export(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
            self._perform_export_bot(bot_id, fmt_idx[0], opt_unbind[0], opt_no_db[0], opt_no_logs[0], opt_files_attached[0])
        outer.addView(self._picker_button(act, self._t('export_btn'), on_do_export), LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16))
        self._picker_show_animated(sheet, outer)
        try:
            options_wrap.post(center_options_row)
        except Exception:
            pass

    def _perform_export_bot(self, bot_id, fmt, unbind, no_db, no_logs=False, files_attached=False):
        try:
            bot = self._get_bot(bot_id)
            if not bot:
                return
            raw_uname = str(bot.get("username") or bot_id or "bot").lstrip("@").strip()
            uname = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw_uname) or str(bot_id)
            if bot.get("bot_type") == "custom_python" and fmt in (1, 2):
                code_str = str(bot.get("custom_code") or "")
                if not code_str:
                    sb_dir_e = bot.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                    bp_e = os.path.join(sb_dir_e, "bot.py")
                    if os.path.exists(bp_e):
                        with open(bp_e, "r", encoding="utf-8", errors="replace") as bf:
                            code_str = bf.read()
                if unbind and bot.get("token"):
                    code_str = code_str.replace(str(bot.get("token")), "YOUR_BOT_TOKEN")
                code_name = f"{uname}_bot.py"
                out_path = os.path.join(get_cache_dir(), f"{uname}_py.zip")
                if os.path.exists(out_path):
                    os.remove(out_path)
                added_files = set()
                with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.writestr(code_name, code_str.encode("utf-8"))
                    if not no_db:
                        zf.writestr("db.json", json.dumps(bot.get("users") or {}, ensure_ascii=False, indent=2).encode("utf-8"))
                    if not no_logs:
                        log_p = self._get_bot_log_path(bot_id)
                        if os.path.exists(log_p):
                            zf.write(log_p, "bot.log")
                    for fld_k in ("files_dir", "sandbox_dir"):
                        d_p = bot.get(fld_k) or ""
                        if d_p and os.path.isdir(d_p):
                            for fn_i in os.listdir(d_p):
                                fp_i = os.path.join(d_p, fn_i)
                                if os.path.isfile(fp_i) and fn_i != "bot.py" and fn_i not in added_files:
                                    added_files.add(fn_i)
                                    zf.write(fp_i, f"files/{fn_i}")
            elif fmt in (1, 2):
                media_b64 = self._collect_export_media_b64(bot)
                code_str = self._generate_python_export(bot, unbind, no_b64=files_attached) if fmt == 1 else self._generate_js_export(bot, unbind, no_b64=files_attached)
                code_name = f"{uname}_bot.py" if fmt == 1 else f"{uname}_worker.js"
                out_path = os.path.join(get_cache_dir(), f"{uname}_{'py' if fmt == 1 else 'js'}.zip")
                if os.path.exists(out_path):
                    os.remove(out_path)
                with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.writestr(code_name, code_str.encode("utf-8"))
                    if not no_db:
                        zf.writestr("db.json", json.dumps(bot.get("users") or {}, ensure_ascii=False, indent=2).encode("utf-8"))
                    if not no_logs:
                        log_p = self._get_bot_log_path(bot_id)
                        if os.path.exists(log_p):
                            zf.write(log_p, "bot.log")
                    if files_attached and media_b64:
                        import base64 as _b64
                        for mp, b64v in media_b64.items():
                            try:
                                raw_b64 = b64v.get("b64") if isinstance(b64v, dict) else b64v
                                fname = (b64v.get("name") if isinstance(b64v, dict) else None) or os.path.basename(str(mp))
                                if raw_b64:
                                    zf.writestr(f"files/{fname}", _b64.b64decode(raw_b64))
                            except Exception:
                                pass
            else:
                out_path = os.path.join(get_cache_dir(), f"{uname}.botbuilder")
                if os.path.exists(out_path):
                    os.remove(out_path)
                b_copy = json.loads(json.dumps(bot, ensure_ascii=False))
                if b_copy.get("bot_type") == "custom_python" and not str(b_copy.get("custom_code") or ""):
                    sb_dir_c = b_copy.get("sandbox_dir") or os.path.join(self._get_bot_dir(bot_id), "sandbox")
                    bp_c = os.path.join(sb_dir_c, "bot.py")
                    if os.path.exists(bp_c):
                        with open(bp_c, "r", encoding="utf-8", errors="replace") as bf:
                            b_copy["custom_code"] = bf.read()
                if unbind:
                    b_copy["token"] = ""
                    b_copy["tg_id"] = 0
                    b_copy["username"] = ""
                    b_copy["name"] = "Bot"
                if no_db:
                    b_copy["users"] = {}
                with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.writestr("bot.json", json.dumps(b_copy, ensure_ascii=False, indent=2))
                    if not no_logs:
                        log_p = self._get_bot_log_path(bot_id)
                        if os.path.exists(log_p):
                            zf.write(log_p, "bot.log")
                    if not unbind:
                        av_p = bot.get("avatar_path") or ""
                        if av_p and os.path.exists(av_p):
                            zf.write(av_p, "avatar.jpg")
            self._bot_log(bot_id, "INFO", f"Bot exported (fmt={fmt}, unbind={unbind}, no_db={no_db})")
            frag = get_last_fragment()
            if frag is not None:
                ShareDelegateClass = jclass("org.telegram.ui.Components.ShareAlert$ShareAlertDelegate")
                class ShareDelegate(dynamic_proxy(ShareDelegateClass)):
                    def __init__(self, plugin):
                        super().__init__()
                        self.plugin = plugin
                    def didShare(self):
                        run_on_ui_thread(lambda: BulletinHelper.show_success(self.plugin._t('export_success')), 400)
                    def didCopy(self):
                        return False
                share_alert = ShareAlert(frag.getParentActivity(), None, None, out_path, None, None, False, None, None, False, False, False, None, None)
                share_alert.setDelegate(ShareDelegate(self))
                frag.showDialog(share_alert)
        except Exception as e:
            self._bot_log(bot_id, "ERROR", f"Export error: {e}")
            self._show_error_bulletin(self._t('export_error'), str(e))

    def _add_document_hook(self):
        if self._doc_hook_installed:
            return
        self._doc_hook_installed = True
        plugin_ref = self
        class BotBuilderDocHook(MethodHook):
            def before_hooked_method(self, param):
                try:
                    f = param.args[0]
                    filename = str(param.args[1] or "")
                    if filename.lower().endswith(".botbuilder"):
                        param.setResult(False)
                        plugin_ref._handle_botbuilder_file(f.getAbsolutePath(), act=param.args[3])
                except Exception:
                    pass
        try:
            android_utils = find_class("org.telegram.messenger.AndroidUtilities")
            for method in android_utils.getClass().getDeclaredMethods():
                if repr(method) == "<java.lang.reflect.Method 'public static boolean org.telegram.messenger.AndroidUtilities.openForView(java.io.File,java.lang.String,java.lang.String,android.app.Activity,org.telegram.ui.ActionBar.Theme$ResourcesProvider,boolean)'>":
                    method.setAccessible(True)
                    self.hook_method(method, BotBuilderDocHook(), 2147483647)
                    break
        except Exception:
            pass

    def _handle_botbuilder_file(self, file_path, act=None):
        try:
            with zipfile.ZipFile(file_path, "r") as zf:
                names = zf.namelist()
                if "bot.json" not in names:
                    py_files = [n for n in names if n.endswith(".py") and "/" not in n]
                    js_files = [n for n in names if n.endswith(".js") and "/" not in n]
                    if py_files:
                        code_s = zf.read(py_files[0]).decode("utf-8", errors="replace")
                        if "HANDLERS" in code_s and "MESSAGES" in code_s:
                            self._import_botbuilder_export_py_code(code_s, py_files[0])
                        else:
                            self._import_arbitrary_python_bot_code(code_s, py_files[0])
                        return
                    elif js_files:
                        code_s = zf.read(js_files[0]).decode("utf-8", errors="replace")
                        self._import_botbuilder_export_js_code(code_s, js_files[0])
                        return
                bot_data = json.loads(zf.read("bot.json").decode("utf-8"))
                log_bytes = zf.read("bot.log") if "bot.log" in zf.namelist() else b""
                av_bytes = zf.read("avatar.jpg") if "avatar.jpg" in zf.namelist() else b""
            def _show():
                frag = get_last_fragment()
                host_act = act if act is not None else (frag.getParentActivity() if frag else None)
                if not host_act:
                    return
                bname = str(bot_data.get("name") or "Bot")
                buname = str(bot_data.get("username") or "")
                hs = bot_data.get("handlers") or {}
                h_count = sum(len(hs.get(k, [])) for k in ("commands", "texts", "callbacks", "links"))
                body_txt = f"{bname} (@{buname})\n{self._t('handlers')}: {h_count}"
                def on_import(v=None):
                    try:
                        sheet.dismiss()
                    except Exception:
                        pass
                    def _finish_bb_import(tok_override=None):
                        try:
                            if tok_override:
                                bot_data["token"] = str(tok_override).strip()
                                try:
                                    self._enrich_bot_from_token(bot_data["token"], bot_data.get("id") or "tmp", bot_data)
                                except Exception:
                                    pass
                            new_id = uuid.uuid4().hex[:10]
                            bdir = self._get_bot_dir(new_id)
                            bot_data["id"] = new_id
                            if av_bytes:
                                av_p = os.path.join(bdir, "avatar.jpg")
                                with open(av_p, "wb") as f:
                                    f.write(av_bytes)
                                bot_data["avatar_path"] = av_p
                            if log_bytes:
                                with open(self._get_bot_log_path(new_id), "wb") as f:
                                    f.write(log_bytes)
                            bots = self._load_bots()
                            bots.append(bot_data)
                            self._save_bots(bots)
                            self._bot_log(new_id, "INFO", f"Bot imported: {bot_data.get('name') or bname}")
                            self._show_import_success_bulletin(new_id, bot_data.get('name') or bname)
                            self._reload_ui()
                        except Exception as ie:
                            pass
                            self._show_error_bulletin(self._t('import_error'), str(ie))
                    existing_tok = str(bot_data.get("token") or "").strip()
                    if not existing_tok or existing_tok == "YOUR_BOT_TOKEN":
                        self._prompt_import_token_dialog(lambda t: _finish_bb_import(t))
                        return
                    if False:
                        new_id = uuid.uuid4().hex[:10]
                        bdir = self._get_bot_dir(new_id)
                        bot_data["id"] = new_id
                    _finish_bb_import()
                sheet, outer, _ = self._info_sheet(
                    host_act, frag,
                    self._t('import_bot_title'),
                    self._t('import_bot_confirm', name=bname, username=buname),
                    ("mr_vestr/10", 10),
                    body=body_txt,
                    body_gravity=Gravity.CENTER,
                    body_keep_scroll=True,
                    button_text=self._t('import_btn'),
                    on_button=on_import
                )
            run_on_ui_thread(_show)
        except Exception as e:
            pass
            self._show_error_bulletin(self._t('import_error'), str(e))

    def _confirm_delete_bot(self, bot_id):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        bname = bot.get("name") or "Bot"
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_bot_title'))
        builder.set_message(self._t('delete_bot_confirm', name=bname))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._stop_bot(bot_id, silent=True)
            try:
                import sys as _sys, shutil as _shutil
                bdir = self._get_bot_dir(bot_id)
                deps_p = os.path.join(bdir, "sandbox", "deps")
                deps_norm = os.path.abspath(deps_p)
                while deps_p in _sys.path:
                    _sys.path.remove(deps_p)
                for _mk, _mv in list(_sys.modules.items()):
                    if _mv is None:
                        continue
                    _mfile = str(getattr(_mv, "__file__", "") or "")
                    if _mfile and os.path.abspath(_mfile).startswith(deps_norm):
                        _sys.modules.pop(_mk, None)
                        continue
                    _mpath = getattr(_mv, "__path__", None)
                    if _mpath:
                        try:
                            if any(os.path.abspath(str(_mp)).startswith(deps_norm) for _mp in _mpath):
                                _sys.modules.pop(_mk, None)
                        except Exception:
                            pass
                if os.path.exists(bdir):
                    _shutil.rmtree(bdir, ignore_errors=True)
            except Exception:
                pass
            bots = [b for b in self._load_bots() if str(b.get("id")) != str(bot_id)]
            self._save_bots(bots)
            try:
                shutil.rmtree(self._get_bot_dir(bot_id), ignore_errors=True)
            except Exception:
                pass
            pass
            BulletinHelper.show_with_button(self._t('bot_deleted', name=bname), getattr(R_tg.raw, 'done', 0), self._t('close'), lambda: None, None)
            try:
                if frag:
                    frag.finishFragment()
            except Exception:
                pass
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _compute_next_broadcast_ts(self, bc, from_ts=None):
        now = float(from_ts if from_ts is not None else time.time())
        stype = str(bc.get("schedule_type") or "interval")
        if stype == "exact":
            raw_dt = str(bc.get("exact_datetime") or "").strip()
            if not raw_dt:
                return 0.0
            try:
                dt = datetime.strptime(raw_dt, "%d.%m.%Y %H:%M")
                return dt.timestamp()
            except Exception:
                return 0.0
        if stype == "weekly":
            wds = set(int(x) for x in (bc.get("weekdays") or []) if 0 <= int(x) <= 6)
            if not wds:
                return 0.0
            t_str = str(bc.get("weekly_time") or "12:00").strip()
            try:
                hh, mm = [int(p) for p in t_str.split(":", 1)]
                if not (0 <= hh <= 23 and 0 <= mm <= 59):
                    return 0.0
            except Exception:
                hh, mm = 12, 0
            now_dt = datetime.fromtimestamp(now)
            for add_days in range(0, 8):
                cand = (now_dt + timedelta(days=add_days)).replace(hour=hh, minute=mm, second=0, microsecond=0)
                if cand.weekday() in wds and cand.timestamp() > now:
                    return cand.timestamp()
            return 0.0
        try:
            val = max(1, int(bc.get("interval_value") or 1))
        except Exception:
            val = 1
        unit = str(bc.get("interval_unit") or "days")
        base_dt = datetime.fromtimestamp(now)
        if unit == "minutes":
            return (base_dt + timedelta(minutes=val)).timestamp()
        if unit == "hours":
            return (base_dt + timedelta(hours=val)).timestamp()
        if unit == "days":
            return (base_dt + timedelta(days=val)).timestamp()
        if unit == "weeks":
            return (base_dt + timedelta(weeks=val)).timestamp()
        if unit == "months":
            total_m = (base_dt.month - 1) + val
            ny = base_dt.year + (total_m // 12)
            nm = (total_m % 12) + 1
            import calendar as _cal
            max_d = _cal.monthrange(ny, nm)[1]
            nd = min(base_dt.day, max_d)
            return base_dt.replace(year=ny, month=nm, day=nd).timestamp()
        return (base_dt + timedelta(days=val)).timestamp()

    def _format_broadcast_schedule_summary(self, bc):
        stype = str(bc.get("schedule_type") or "interval")
        if stype == "exact":
            raw_dt = str(bc.get("exact_datetime") or "").strip()
            return raw_dt or self._t('broadcast_none_selected')
        if stype == "weekly":
            wd_keys = ["wd_mon", "wd_tue", "wd_wed", "wd_thu", "wd_fri", "wd_sat", "wd_sun"]
            wds = sorted(set(int(x) for x in (bc.get("weekdays") or []) if 0 <= int(x) <= 6))
            days_s = ", ".join(self._t(wd_keys[d]) for d in wds) if wds else self._t('broadcast_weekdays_none')
            t_str = str(bc.get("weekly_time") or "12:00")
            return f"{days_s} {t_str}"
        val = max(1, int(bc.get("interval_value") or 1))
        unit = str(bc.get("interval_unit") or "days")
        unit_label = self._t(f"broadcast_unit_{unit}")
        return f"{val} {unit_label.lower()}"

    def _create_new_broadcast(self, bot_id):
        bot = self._get_bot(bot_id)
        existing = (bot.get("broadcasts") or []) if bot else []
        used_names = {str(x.get("name") or "") for x in existing}
        n = 1
        while self._t('default_broadcast_name', n=n) in used_names or t('default_broadcast_name', lang='ru', n=n) in used_names:
            n += 1
        new_name = self._t('default_broadcast_name', n=n)
        bc_id = uuid.uuid4().hex[:8]
        new_bc = {
            "id": bc_id,
            "name": new_name,
            "enabled": True,
            "message_id": "",
            "message_ids": [],
            "schedule_type": "interval",
            "interval_value": 1,
            "interval_unit": "days",
            "weekdays": [0],
            "weekly_time": "12:00",
            "exact_datetime": "",
            "audience_mode": "all",
            "target_ids": [],
            "last_run_at": 0.0,
            "next_run_at": 0.0,
            "last_sent_count": 0,
            "sent_done": False,
        }
        new_bc["next_run_at"] = self._compute_next_broadcast_ts(new_bc)
        def _upd(b):
            b.setdefault("broadcasts", []).append(new_bc)
        self._update_bot(bot_id, _upd)
        self._reload_ui()

    def _confirm_delete_broadcast(self, bot_id, bc_id, bc_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_broadcast'))
        builder.set_message(self._t('delete_broadcast_confirm', name=bc_name))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._update_bot(bot_id, lambda b: b.update({"broadcasts": [x for x in (b.get("broadcasts") or []) if str(x.get("id")) != str(bc_id)]}))
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _update_broadcast_field(self, bot_id, bc_id, field, value, reload_ui=False):
        def _upd(b):
            for bc in (b.get("broadcasts") or []):
                if str(bc.get("id")) == str(bc_id):
                    bc[field] = value
                    if field in ("schedule_type", "interval_value", "interval_unit", "weekdays", "weekly_time", "exact_datetime", "enabled"):
                        if field == "exact_datetime":
                            bc["sent_done"] = False
                        bc["next_run_at"] = self._compute_next_broadcast_ts(bc) if bc.get("enabled", True) else 0.0
                    break
        self._update_bot(bot_id, _upd)
        if reload_ui:
            self._reload_ui()

    def _get_broadcast_message_ids(self, bc):
        if not isinstance(bc, dict):
            return []
        mids = [str(x) for x in (bc.get("message_ids") or []) if str(x).strip()]
        if mids:
            return mids
        mid = str(bc.get("message_id") or "").strip()
        return [mid] if mid else []

    def _confirm_detach_broadcast_message(self, bot_id, bc_id, m_idx, m_title):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('detach_message'))
        builder.set_message(self._t('detach_message_confirm', name=m_title))
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                for item in (b.get("broadcasts") or []):
                    if str(item.get("id")) == str(bc_id):
                        cur = self._get_broadcast_message_ids(item)
                        if 0 <= m_idx < len(cur):
                            cur.pop(m_idx)
                        item["message_ids"] = cur
                        item["message_id"] = cur[0] if cur else ""
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_positive_button(self._t('detach_message'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_remove_broadcast_user(self, bot_id, bc_id, uid_s):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('broadcast_remove_user_confirm'))
        builder.set_message(f"ID: {uid_s}")
        def on_del(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            def _upd(b):
                for item in (b.get("broadcasts") or []):
                    if str(item.get("id")) == str(bc_id):
                        item["target_ids"] = [x for x in (item.get("target_ids") or []) if str(x) != str(uid_s)]
                        break
            self._update_bot(bot_id, _upd)
            self._reload_ui()
        builder.set_positive_button(self._t('delete'), on_del)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_send_broadcast_now(self, bot_id, bc_id, bc_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('broadcast_send_now'))
        builder.set_message(self._t('broadcast_send_now_confirm', name=bc_name))
        def on_go(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            threading.Thread(target=self._execute_broadcast, args=(bot_id, bc_id, True), daemon=True).start()
        builder.set_positive_button(self._t('broadcast_send_now'), on_go)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        builder.show()

    def _execute_broadcast(self, bot_id, bc_id, manual=False):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        bc = next((x for x in (bot.get("broadcasts") or []) if str(x.get("id")) == str(bc_id)), None)
        if not bc:
            return
        token = str(bot.get("token") or "").strip()
        if not token:
            return
        mids = self._get_broadcast_message_ids(bc)
        msg_map = {str(m.get("id")): m for m in (bot.get("messages") or [])}
        msg_objs = [msg_map[m_id] for m_id in mids if m_id in msg_map]
        if not msg_objs:
            if manual:
                run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('broadcast_no_message')))
            return

        users = bot.get("users") or {}
        aud_mode = str(bc.get("audience_mode") or "all")
        t_ids = set(str(x).strip() for x in (bc.get("target_ids") or []) if str(x).strip())

        recipients = []
        if aud_mode == "all":
            for uid_k, u in users.items():
                recipients.append((str(u.get("id") or uid_k), u))
        elif aud_mode == "all_not_blocked":
            for uid_k, u in users.items():
                if not u.get("blocked"):
                    recipients.append((str(u.get("id") or uid_k), u))
        elif aud_mode == "blocked_only":
            for uid_k, u in users.items():
                if u.get("blocked"):
                    recipients.append((str(u.get("id") or uid_k), u))
        elif aud_mode == "except":
            for uid_k, u in users.items():
                uid_s = str(u.get("id") or uid_k)
                if not u.get("blocked") and uid_s not in t_ids:
                    recipients.append((uid_s, u))
        elif aud_mode == "selected":
            for uid_s in t_ids:
                u = users.get(uid_s)
                if u is None:
                    u = next((uv for uv in users.values() if str(uv.get("id")) == uid_s), None)
                if u is not None:
                    if not u.get("blocked"):
                        recipients.append((uid_s, u))
                else:
                    recipients.append((uid_s, {"id": uid_s, "name": uid_s, "username": ""}))
        if not recipients:
            if manual:
                run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('broadcast_no_recipients')))
            return
        if manual:
            bname = str(bc.get("name") or "")
            run_on_ui_thread(lambda nm=bname: BulletinHelper.show_info(self._t('broadcast_started', name=nm)))
        ok_cnt = 0
        err_cnt = 0
        for uid_s, u_dict in recipients:
            try:
                chat_id_val = int(uid_s) if re.match(r"^-?\d+$", str(uid_s)) else uid_s
                for m_obj in msg_objs:
                    raw_text = str(m_obj.get("text") or "")
                    rendered = self._render_placeholders_dict(raw_text, u_dict, bot=bot)
                    self._send_bot_message(token, chat_id_val, rendered, handler=m_obj, user=u_dict)
                ok_cnt += 1
            except Exception as ex:
                err_cnt += 1
                self._bot_log(bot_id, "WARN", f"Broadcast {bc_id} to {uid_s} failed: {ex}")
            time.sleep(0.05)
        now_ts = time.time()
        def _mark_done(b):
            for item in (b.get("broadcasts") or []):
                if str(item.get("id")) == str(bc_id):
                    item["last_run_at"] = now_ts
                    item["last_sent_count"] = ok_cnt
                    if not manual:
                        if str(item.get("schedule_type") or "interval") == "exact":
                            item["sent_done"] = True
                            item["next_run_at"] = 0.0
                        else:
                            item["next_run_at"] = self._compute_next_broadcast_ts(item, from_ts=now_ts)
                    break
        self._update_bot(bot_id, _mark_done)
        self._bot_log(bot_id, "INFO", f"Broadcast {bc_id} finished: ok={ok_cnt}, err={err_cnt}")
        if manual:
            run_on_ui_thread(lambda o=ok_cnt, e=err_cnt: BulletinHelper.show_success(self._t('broadcast_finished', ok=o, err=e)))

    def _run_broadcast_scheduler(self, bot_id, runner):
        while runner.get("running") and not runner["stop_event"].is_set():
            try:
                bot = self._get_bot(bot_id)
                if bot:
                    now = time.time()
                    now_dt = datetime.fromtimestamp(now)
                    for bc in list(bot.get("broadcasts") or []):
                        if not bc.get("enabled", True):
                            continue
                        if not self._get_broadcast_message_ids(bc):
                            continue
                        bc_id = bc.get("id")
                        stype = str(bc.get("schedule_type") or "interval")
                        should_run = False
                        if stype == "exact":
                            if not bc.get("sent_done"):
                                target_ts = self._compute_next_broadcast_ts(bc)
                                if target_ts > 0 and 0 <= (now - target_ts) < 86400:
                                    should_run = True
                        elif stype == "weekly":
                            wds = set(int(x) for x in (bc.get("weekdays") or []) if 0 <= int(x) <= 6)
                            if now_dt.weekday() in wds:
                                t_str = str(bc.get("weekly_time") or "12:00").strip()
                                try:
                                    hh, mm = [int(p) for p in t_str.split(":", 1)]
                                except Exception:
                                    hh, mm = 12, 0
                                sched_today = now_dt.replace(hour=hh, minute=mm, second=0, microsecond=0).timestamp()
                                last_run = float(bc.get("last_run_at") or 0)
                                if now >= sched_today and (now - sched_today) < 3600 and last_run < sched_today:
                                    should_run = True
                        else:
                            next_ts = float(bc.get("next_run_at") or 0)
                            if next_ts <= 0:
                                n_ts = self._compute_next_broadcast_ts(bc, from_ts=now)
                                self._update_broadcast_field(bot_id, bc_id, "next_run_at", n_ts)
                            elif now >= next_ts:
                                should_run = True
                        if should_run:
                            self._execute_broadcast(bot_id, bc_id, manual=False)
            except Exception as e:
                self._bot_log(bot_id, "ERROR", f"Broadcast scheduler error: {e}")
            runner["stop_event"].wait(15.0)

    def _set_users_search(self, val):
        self._users_search_query = str(val or '')
        self._reload_ui()

    def _toggle_users_view_mode(self):
        self._users_table_mode = not bool(self._users_table_mode)
        self._reload_ui()

    def _set_user_blocked(self, bot_id, uid_key, blocked):
        uname = [uid_key]
        def _upd(b):
            u = (b.get("users") or {}).get(str(uid_key))
            if u is not None:
                u["blocked"] = bool(blocked)
                uname[0] = u.get("name") or uid_key
        self._update_bot(bot_id, _upd)
        self._bot_log(bot_id, "INFO", f"User {uid_key} blocked={blocked}")
        msg = self._t('user_blocked', name=uname[0]) if blocked else self._t('user_unblocked', name=uname[0])
        run_on_ui_thread(lambda: BulletinHelper.show_info(msg))
        self._reload_ui()

    def _delete_user_completely(self, bot_id, uid_key):
        uname = [str(uid_key)]
        av_paths = []
        def _upd(b):
            users = b.get("users") or {}
            to_del = []
            for k, v in list(users.items()):
                if str(k) == str(uid_key) or str((v or {}).get("id")) == str(uid_key):
                    to_del.append(k)
                    if isinstance(v, dict):
                        if v.get("name"):
                            uname[0] = str(v.get("name"))
                        if v.get("avatar_path"):
                            av_paths.append(str(v.get("avatar_path")))
            for k in to_del:
                users.pop(k, None)
            for bc in (b.get("broadcasts") or []):
                if isinstance(bc, dict) and isinstance(bc.get("target_ids"), list):
                    bc["target_ids"] = [x for x in bc["target_ids"] if str(x) != str(uid_key)]
        self._update_bot(bot_id, _upd)
        try:
            av_paths.append(os.path.join(self._get_bot_dir(bot_id), "user_avatars", f"{uid_key}.jpg"))
            for p in av_paths:
                if p and os.path.exists(p):
                    os.remove(p)
        except Exception:
            pass
        self._bot_log(bot_id, "INFO", f"User {uid_key} completely deleted")
        run_on_ui_thread(lambda n=uname[0]: BulletinHelper.show_info(self._t('user_deleted', name=n)))
        self._reload_ui()

    def _confirm_delete_user(self, bot_id, uid_key, u_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('delete_user_title'))
        builder.set_message(self._t('delete_user_confirm', name=u_name))
        def on_yes(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._delete_user_completely(bot_id, uid_key)
        builder.set_positive_button(self._t('delete_user'), on_yes)
        builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _confirm_unblock_user(self, bot_id, uid_key, u_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('unblock_user_title'))
        builder.set_message(self._t('unblock_user_confirm', name=u_name))
        def on_yes(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._set_user_blocked(bot_id, uid_key, False)
        builder.set_positive_button(self._t('unblock_user'), on_yes)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        builder.show()

    def _confirm_block_user(self, bot_id, uid_key, u_name):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        builder = AlertDialogBuilder(act)
        builder.set_title(self._t('block_user_title'))
        builder.set_message(self._t('block_user_confirm', name=u_name))
        def on_yes(d, w):
            try:
                d.dismiss()
            except Exception:
                pass
            self._set_user_blocked(bot_id, uid_key, True)
        builder.set_positive_button(self._t('block_user'), on_yes)
        builder.set_negative_button(self._t('close'), lambda d, w: d.dismiss())
        try:
            builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
        except Exception:
            pass
        builder.show()

    def _prompt_add_user_state_picker(self, bot_id, uid_k):
        bot = self._get_bot(bot_id) or {}
        u_obj = (bot.get("users") or {}).get(str(uid_k)) or {}
        cur_sts = {str(x).strip() for x in (u_obj.get("states") or []) if str(x).strip()}
        known = set()
        for ur in (bot.get("users") or {}).values():
            if isinstance(ur, dict):
                for s in (ur.get("states") or []):
                    ss = str(s).strip()
                    if ss:
                        known.add(ss)
        def _scan_st(steps_list):
            for st in (steps_list or []):
                if not isinstance(st, dict):
                    continue
                t = str(st.get("type") or "")
                if t in ("add_state", "remove_state"):
                    sn = str(st.get("state") or "").strip()
                    if sn and sn != "*":
                        known.add(sn)
                elif t == "if_else":
                    if str(st.get("cond_type") or "") in ("has_state", "not_has_state"):
                        sv = str(st.get("cond_value") or "").strip()
                        if sv:
                            known.add(sv)
                    _scan_st(st.get("then_steps") or [])
                    _scan_st(st.get("else_steps") or [])
        for fn in (bot.get("functions") or []):
            if isinstance(fn, dict):
                _scan_st(fn.get("steps") or [])
        avail = sorted([s for s in known if s not in cur_sts])
        opts = [(s, "", "", "msg_settings") for s in avail]
        def _on_sel(idx):
            if 0 <= idx < len(avail):
                self._add_user_state(bot_id, uid_k, avail[idx])
                self._reload_ui()
        def _open_reg():
            class _OpenRegRun(dynamic_proxy(Runnable)):
                def run(self_r):
                    self._prompt_register_user_state_dialog(bot_id, uid_k)
            AndroidUtilities.runOnUIThread(_OpenRegRun(), 140)
        self._show_templates_action_sheet(
            self._t('add_state_btn'), opts, _on_sel,
            subtitle=(self._t('no_user_states') if not opts else ""),
            action_pill=('msg_add', self._t('register_state_btn'), _open_reg)
        )

    def _confirm_delete_user_state(self, bot_id, uid_k, state_name):
        def _show():
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            builder = AlertDialogBuilder(act)
            builder.set_title(self._t('delete_state_title'))
            builder.set_message(self._t('delete_state_confirm', name=state_name))
            def _yes(d, w):
                try:
                    d.dismiss()
                except Exception:
                    pass
                self._remove_user_state(bot_id, uid_k, state_name)
                self._reload_ui()
            builder.set_positive_button(self._t('delete'), _yes)
            builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
            try:
                builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
            except Exception:
                pass
            builder.show()
        run_on_ui_thread(_show)

    def _confirm_delete_user_var(self, bot_id, uid_k, var_name):
        def _show():
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not act:
                return
            builder = AlertDialogBuilder(act)
            builder.set_title(self._t('delete_var_title'))
            builder.set_message(self._t('delete_var_confirm', name=var_name))
            def _yes(d, w):
                try:
                    d.dismiss()
                except Exception:
                    pass
                self._delete_user_var(bot_id, uid_k, var_name)
                self._reload_ui()
            builder.set_positive_button(self._t('delete'), _yes)
            builder.set_negative_button(self._t('cancel'), lambda d, w: d.dismiss())
            try:
                builder.make_button_red(AlertDialogBuilder.BUTTON_POSITIVE)
            except Exception:
                pass
            builder.show()
        run_on_ui_thread(_show)
