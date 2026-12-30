from ..core.deps import *

class _Bot_Settings_trigger_edit_6Mixin:
    def create_trigger_edit_submenu(self, bot_id, h_type, h_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        handler = None
        for h in ((bot.get("handlers") or {}).get(h_type, []) or []):
            if str(h.get("id")) == str(h_id):
                handler = h
                break
        if not handler:
            return [Text(text=self._t('nothing_here'))]
        trig_keys = {
            "commands": "trigger_command",
            "texts": "trigger_text",
            "callbacks": "trigger_callback",
            "links": "trigger_link",
        }
        items = []
        items.append(Header(text=self._t('main_section')))
        items.append(Input(
            key=f"bb_trig_{bot_id}_{h_id}",
            text=self._t(trig_keys.get(h_type, "trigger_command")),
            subtext=(self._t('trigger_text_any_hint') if h_type == "texts" else ""),
            default=str(handler.get("trigger") or ""),
            icon='msg_edit',
            on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._update_trigger_value(b, ht, hi, val)
        ))
        if h_type == "commands":
            show_menu = bool(handler.get("show_in_menu", False))
            items.append(Switch(
                key=f"bb_sm_{bot_id}_{h_id}",
                text=self._t('show_in_menu'),
                icon='msg_list',
                default=show_menu,
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._toggle_cmd_menu(b, ht, hi, val)
            ))
            if show_menu:
                items.append(Input(
                    key=f"bb_cd_{bot_id}_{h_id}",
                    text=self._t('command_desc'),
                    default=str(handler.get("command_description") or ""),
                    icon='msg_edit',
                    on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._update_handler_field(b, ht, hi, "command_description", val)
                ))
        if h_type == "callbacks":
            items.append(Switch(
                key=f"bb_rep_{bot_id}_{h_id}",
                text=self._t('replace_message'),
                icon='msg_replace',
                default=bool(handler.get("replace_message", False)),
                on_change=lambda val, b=bot_id, ht=h_type, hi=h_id: self._update_handler_field(b, ht, hi, "replace_message", bool(val))
            ))
        items.append(Divider())
        items.append(Header(text=self._t('messages_menu')))
        msg_map = {str(m.get("id")): m for m in (bot.get("messages") or [])}
        items.append(Text(
            text=self._t('attach_message'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._pick_trigger_message_dialog(b, ht, hi)
        ))
        attached_mids = self._get_handler_message_ids(handler)
        msg_titles = []
        for m_idx, mid in enumerate(attached_mids):
            m_obj = msg_map.get(str(mid))
            m_title = str(m_obj.get("name") or mid) if m_obj else f"[{mid}]"
            m_str = m_title
            msg_titles.append(m_str)
            items.append(Text(
                text=m_str,
                icon='msg_edit',
                on_click=lambda c, b=bot_id, ht=h_type, hi=h_id, idx=m_idx, t=m_title: self._confirm_detach_trigger_message(b, ht, hi, idx, t)
            ))
        if attached_mids:
            items.append(Divider(text=self._t('drag_to_reorder_hint')))
        else:
            items.append(Divider())
        items.append(Header(text=self._t('processors_menu')))
        items.append(Text(
            text=self._t('attach_processor'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id, ht=h_type, hi=h_id: self._pick_attach_function(b, ht, hi)
        ))
        attached = list(handler.get("functions") or [])
        proc_titles = []
        if attached:
            fn_map = {str(fn.get("id")): fn for fn in (bot.get("functions") or [])}
            for f_idx, fid in enumerate(attached):
                fn_obj = fn_map.get(str(fid))
                fn_title = str(fn_obj.get("name") or fid) if fn_obj else f"[{fid}]"
                t_str = fn_title
                proc_titles.append(t_str)
                items.append(Text(
                    text=t_str,
                    icon='msg_settings',
                    on_click=lambda c, b=bot_id, ht=h_type, hi=h_id, idx=f_idx, t=fn_title: self._confirm_detach_processor(b, ht, hi, idx, t)
                ))
            items.append(Divider(text=self._t('drag_to_reorder_hint')))
        self._pending_reorder_info = {
            "bot_id": bot_id,
            "h_type": h_type,
            "h_id": h_id,
            "mids": list(attached_mids),
            "msg_titles": msg_titles,
            "fids": list(attached),
            "proc_titles": proc_titles,
        }
        return items
