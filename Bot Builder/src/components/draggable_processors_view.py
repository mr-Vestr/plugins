from ..core.deps import *

class _Bot_Ui_create_draggable_processors_view_34Mixin:
    def _create_draggable_processors_view(self, context, bot_id, h_type, h_id, bot, attached_ids):
        dp = AndroidUtilities.dp
        frag = get_last_fragment()
        prov = frag.getResourceProvider() if (frag and hasattr(frag, "getResourceProvider")) else None
        fn_map = {str(fn.get("id")): fn for fn in (bot.get("functions") or [])}

        try:
            URV = find_class("org.telegram.ui.Components.UniversalRecyclerView")
            UItemCls = find_class("org.telegram.ui.Components.UItem")
            Cb2 = find_class("org.telegram.messenger.Utilities$Callback2")
            Cb5 = find_class("org.telegram.messenger.Utilities$Callback5")
            Cb5Ret = find_class("org.telegram.messenger.Utilities$Callback5Return")
            OnTouchCls = find_class("android.view.View$OnTouchListener")
            if URV is not None and UItemCls is not None and Cb2 is not None and Cb5 is not None and Cb5Ret is not None:
                cur_ids = list(attached_ids)
                try:
                    ContextCompatCls = find_class("androidx.core.content.ContextCompat")
                    r_id = getattr(R_tg.drawable, 'list_reorder', 0)
                    if r_id and ContextCompatCls is not None:
                        reorder_icon = ContextCompatCls.getDrawable(context, jint(r_id))
                    elif r_id:
                        reorder_icon = context.getResources().getDrawable(jint(r_id))
                    else:
                        reorder_icon = None
                except Exception:
                    reorder_icon = None
                try:
                    settings_icon = int(getattr(R_tg.drawable, 'msg_settings', 0))
                except Exception:
                    settings_icon = 0

                class _FillItems(dynamic_proxy(Cb2)):
                    def run(self_f, items_list, adapter):
                        try:
                            adapter.reorderSectionStart()
                            for f_idx, fid in enumerate(cur_ids):
                                fn_obj = fn_map.get(str(fid))
                                fn_title = str(fn_obj.get("name") or fid) if fn_obj else f"[{fid}]"
                                u_it = UItemCls.asButton(jint(f_idx + 1), jint(settings_icon), f"{f_idx + 1}. {fn_title}")
                                u_it.object = str(fid)
                                if reorder_icon is not None:
                                    u_it.object2 = reorder_icon
                                items_list.add(u_it)
                            adapter.reorderSectionEnd()
                        except Exception:
                            pass

                class _OnItemClick(dynamic_proxy(Cb5)):
                    def run(self_c, item, view, position, x, y):
                        try:
                            fid_s = str(item.object or "")
                            idx = cur_ids.index(fid_s) if fid_s in cur_ids else (int(item.id) - 1)
                            if 0 <= idx < len(cur_ids):
                                fid = cur_ids[idx]
                                fn_obj = fn_map.get(str(fid))
                                fn_title = str(fn_obj.get("name") or fid) if fn_obj else f"[{fid}]"
                                self._confirm_detach_processor(bot_id, h_type, h_id, idx, fn_title)
                        except Exception:
                            pass

                acc = int(UserConfig.selectedAccount)
                cguid = int(frag.getClassGuid()) if (frag and hasattr(frag, "getClassGuid")) else 0
                _fill_cb = _FillItems()
                _click_cb = _OnItemClick()
                urv = URV(context, jint(acc), jint(cguid), False, _fill_cb, _click_cb, None, prov)
                urv.setNestedScrollingEnabled(False)
                urv.allowReorder(True)

                if OnTouchCls is not None:
                    class _ParentDisallowTouch(dynamic_proxy(OnTouchCls)):
                        def onTouch(self_t, v, ev):
                            try:
                                a = ev.getActionMasked()
                                if a == MotionEvent.ACTION_DOWN:
                                    v.getParent().requestDisallowInterceptTouchEvent(True)
                                elif a in (MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL):
                                    v.getParent().requestDisallowInterceptTouchEvent(False)
                            except Exception:
                                pass
                            return False
                    urv.setOnTouchListener(_ParentDisallowTouch())

                class _OnReordered(dynamic_proxy(Cb2)):
                    def run(self_r, section_id, u_items):
                        try:
                            new_order = []
                            for i in range(int(u_items.size())):
                                it = u_items.get(i)
                                new_order.append(str(it.object))
                            if len(new_order) == len(cur_ids):
                                cur_ids[:] = new_order
                                def _upd(b):
                                    for h in (b.get("handlers") or {}).get(h_type, []):
                                        if str(h.get("id")) == str(h_id):
                                            h["functions"] = list(new_order)
                                            break
                                self._update_bot(bot_id, _upd)
                        except Exception:
                            pass

                _reord_cb = _OnReordered()
                urv.listenReorder(_reord_cb)
                try:
                    if not hasattr(self, "_urv_cb_refs"):
                        self._urv_cb_refs = []
                    self._urv_cb_refs = self._urv_cb_refs[-10:] + [_fill_cb, _click_cb, _reord_cb]
                except Exception:
                    pass
                wrap = LinearLayout(context)
                wrap.setOrientation(LinearLayout.VERTICAL)
                try:
                    wrap.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite))
                except Exception:
                    pass
                list_h_dp = max(50, len(cur_ids) * 50)
                wrap.addView(urv, LayoutHelper.createLinear(-1, list_h_dp))
                hint = TextView(context)
                hint.setText(self._t('drag_to_reorder_hint'))
                hint.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12)
                hint.setPadding(dp(20), dp(4), dp(20), dp(10))
                try:
                    hint.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
                except Exception:
                    pass
                wrap.addView(hint, LayoutHelper.createLinear(-1, -2))
                return wrap
        except Exception as urv_err:
            pass

        wrap = LinearLayout(context)
        wrap.setOrientation(LinearLayout.VERTICAL)
        return wrap
