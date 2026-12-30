from ..core.deps import *

class _Bot_Settings_broadcast_edit_18Mixin:
    def create_broadcast_edit_submenu(self, bot_id, bc_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        bc = None
        for item in (bot.get("broadcasts") or []):
            if str(item.get("id")) == str(bc_id):
                bc = item
                break
        if not bc:
            return [Text(text=self._t('nothing_here'))]
        items = []
        items.append(Header(text=self._t('main_section')))
        items.append(Input(
            key=f"bb_bc_name_{bot_id}_{bc_id}",
            text=self._t('broadcast_name'),
            default=str(bc.get("name") or ""),
            icon='msg_edit',
            on_change=lambda val, b=bot_id, bid=bc_id: self._update_broadcast_field(b, bid, "name", str(val or "").strip() or "Broadcast")
        ))
        items.append(Switch(
            key=f"bb_bc_en_{bot_id}_{bc_id}",
            text=self._t('broadcast_enabled'),
            icon='msg_online',
            default=bool(bc.get("enabled", True)),
            on_change=lambda val, b=bot_id, bid=bc_id: self._update_broadcast_field(b, bid, "enabled", bool(val), reload_ui=True)
        ))
        items.append(Divider())
        items.append(Header(text=self._t('messages_menu')))
        msg_map = {str(m.get("id")): m for m in (bot.get("messages") or [])}
        items.append(Text(
            text=self._t('attach_message'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, bid=bc_id: self._pick_broadcast_message_dialog(b, bid)
        ))
        attached_mids = self._get_broadcast_message_ids(bc)
        msg_titles = []
        for m_idx, mid in enumerate(attached_mids):
            m_obj = msg_map.get(str(mid))
            m_title = str(m_obj.get("name") or mid) if m_obj else f"[{mid}]"
            msg_titles.append(m_title)
            items.append(Text(
                text=m_title,
                icon='msg_edit',
                on_click=lambda c, b=bot_id, bid=bc_id, idx=m_idx, t=m_title: self._confirm_detach_broadcast_message(b, bid, idx, t)
            ))
        if attached_mids:
            items.append(Divider(text=self._t('drag_to_reorder_hint')))
        else:
            items.append(Divider())
        self._pending_reorder_info = {
            "bot_id": bot_id,
            "bc_id": bc_id,
            "h_type": "",
            "h_id": "",
            "mids": list(attached_mids),
            "msg_titles": msg_titles,
            "fids": [],
            "proc_titles": [],
        }
        items.append(Header(text=self._t('broadcast_schedule_section')))
        sched_types = ["interval", "weekly", "exact"]
        cur_stype = str(bc.get("schedule_type") or "interval")
        stype_idx = sched_types.index(cur_stype) if cur_stype in sched_types else 0
        items.append(Selector(
            key=f"bb_bc_stype_{bot_id}_{bc_id}",
            text=self._t('broadcast_schedule_type'),
            items=[
                self._t('broadcast_sched_interval'),
                self._t('broadcast_sched_weekly'),
                self._t('broadcast_sched_exact'),
            ],
            default=stype_idx,
            icon='msg_calendar',
            on_change=lambda idx, b=bot_id, bid=bc_id, arr=sched_types: self._update_broadcast_field(b, bid, "schedule_type", arr[int(idx)], reload_ui=True)
        ))
        if cur_stype == "interval":
            items.append(Input(
                key=f"bb_bc_ival_{bot_id}_{bc_id}",
                text=self._t('broadcast_interval_value'),
                default=str(max(1, int(bc.get("interval_value") or 1))),
                icon='msg_edit',
                on_change=lambda val, b=bot_id, bid=bc_id: self._update_broadcast_field(b, bid, "interval_value", max(1, int(re.sub(r"[^0-9]", "", str(val or "")) or "1")), reload_ui=True)
            ))
            units = ["minutes", "hours", "days", "weeks", "months"]
            cur_unit = str(bc.get("interval_unit") or "days")
            u_idx = units.index(cur_unit) if cur_unit in units else 2
            items.append(Selector(
                key=f"bb_bc_iunit_{bot_id}_{bc_id}",
                text=self._t('broadcast_interval_unit'),
                items=[self._t(f"broadcast_unit_{u}") for u in units],
                default=u_idx,
                icon='msg_stories_timer',
                on_change=lambda idx, b=bot_id, bid=bc_id, arr=units: self._update_broadcast_field(b, bid, "interval_unit", arr[int(idx)], reload_ui=True)
            ))
        elif cur_stype == "weekly":
            wd_keys = ["wd_mon", "wd_tue", "wd_wed", "wd_thu", "wd_fri", "wd_sat", "wd_sun"]
            wds = sorted(set(int(x) for x in (bc.get("weekdays") or []) if 0 <= int(x) <= 6))
            days_lbl = ", ".join(self._t(wd_keys[d]) for d in wds) if wds else self._t('broadcast_weekdays_none')
            items.append(Text(
                text=f"{self._t('broadcast_weekdays')}: {days_lbl}",
                icon='msg_calendar',
                accent=True,
                on_click=lambda c, b=bot_id, bid=bc_id: self._pick_broadcast_weekdays_sheet(b, bid)
            ))
            def _on_wtime_change(val, b=bot_id, bid=bc_id):
                s = str(val or "").strip()
                m = re.match(r"^(\d{1,2}):(\d{2})$", s)
                if m and 0 <= int(m.group(1)) <= 23 and 0 <= int(m.group(2)) <= 59:
                    norm = f"{int(m.group(1)):02d}:{int(m.group(2)):02d}"
                    self._update_broadcast_field(b, bid, "weekly_time", norm, reload_ui=True)
                else:
                    run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('broadcast_invalid_time')))
            items.append(Input(
                key=f"bb_bc_wtime_{bot_id}_{bc_id}",
                text=self._t('broadcast_weekly_time'),
                default=str(bc.get("weekly_time") or "12:00"),
                icon='msg_stories_timer',
                on_change=_on_wtime_change
            ))
        else:
            def _on_exact_change(val, b=bot_id, bid=bc_id):
                s = str(val or "").strip()
                if not s:
                    self._update_broadcast_field(b, bid, "exact_datetime", "", reload_ui=True)
                    return
                try:
                    dt = datetime.strptime(s, "%d.%m.%Y %H:%M")
                    self._update_broadcast_field(b, bid, "exact_datetime", dt.strftime("%d.%m.%Y %H:%M"), reload_ui=True)
                except Exception:
                    run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('broadcast_invalid_datetime')))
            items.append(Input(
                key=f"bb_bc_exact_{bot_id}_{bc_id}",
                text=self._t('broadcast_exact_datetime'),
                subtext=self._t('broadcast_exact_hint'),
                default=str(bc.get("exact_datetime") or ""),
                icon='msg_calendar',
                on_change=_on_exact_change
            ))
        next_ts = float(bc.get("next_run_at") or 0)
        if not next_ts and bc.get("enabled", True):
            next_ts = self._compute_next_broadcast_ts(bc)
        if cur_stype == "exact" and bc.get("sent_done"):
            last_s = datetime.fromtimestamp(float(bc.get("last_run_at") or time.time())).strftime("%d.%m.%Y %H:%M")
            items.append(Divider(text=self._t('broadcast_sent_done', dt=last_s)))
        elif bc.get("enabled", True) and next_ts > 0:
            next_s = datetime.fromtimestamp(next_ts).strftime("%d.%m.%Y %H:%M")
            items.append(Divider(text=self._t('broadcast_next_run', dt=next_s)))
        else:
            items.append(Divider())
        items.append(Header(text=self._t('broadcast_audience_section')))
        aud_modes = ["all", "all_not_blocked", "blocked_only", "except", "selected"]
        cur_aud = str(bc.get("audience_mode") or "all")
        aud_idx = aud_modes.index(cur_aud) if cur_aud in aud_modes else 0
        items.append(Selector(
            key=f"bb_bc_aud_{bot_id}_{bc_id}",
            text=self._t('broadcast_audience_mode'),
            items=[
                self._t('broadcast_aud_all'),
                self._t('broadcast_aud_all_not_blocked'),
                self._t('broadcast_aud_blocked_only'),
                self._t('broadcast_aud_except'),
                self._t('broadcast_aud_selected'),
            ],
            default=aud_idx,
            icon='msg_groups',
            on_change=lambda idx, b=bot_id, bid=bc_id, arr=aud_modes: self._update_broadcast_field(b, bid, "audience_mode", arr[int(idx)], reload_ui=True)
        ))

        if cur_aud in ("except", "selected"):
            t_ids = [str(x) for x in (bc.get("target_ids") or []) if str(x).strip()]
            items.append(Text(
                text=self._t('broadcast_pick_users', n=len(t_ids)),
                icon='msg_contacts',
                accent=True,
                create_sub_fragment=lambda b=bot_id, bid=bc_id: self.create_broadcast_users_submenu(b, bid)
            ))
            items.append(Divider())
        else:
            items.append(Divider())

        items.append(Text(
            text=self._t('broadcast_send_now'),
            icon='msg_send',
            accent=True,
            on_click=lambda c, b=bot_id, bid=bc_id, nm=str(bc.get("name") or ""): self._confirm_send_broadcast_now(b, bid, nm)
        ))
        return items
