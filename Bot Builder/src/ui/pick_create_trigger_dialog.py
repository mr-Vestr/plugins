from ..core.deps import *

class _Bot_Ui_pick_create_trigger_dialog_19Mixin:
    def _pick_create_trigger_dialog(self, bot_id):
        types = ["commands", "texts", "callbacks", "links"]
        trig_icons = {"commands": "msg_bot", "texts": "msg_edit", "callbacks": "msg_reactions", "links": "msg_link2"}
        opts = [(self._t(f"trig_type_{t}"), "", "", trig_icons.get(t, "")) for t in types]
        def _create_chosen(idx):
            h_type = types[idx]
            bot = self._get_bot(bot_id)
            existing = (bot.get("handlers") or {}).get(h_type, []) if bot else []
            if existing:
                lh = existing[-1]
                expected_def = "start" if (h_type == "commands" and len(existing) == 1) else ""
                if (
                    str(lh.get("trigger") or "") in (expected_def, "")
                    and not str(lh.get("message_id") or "").strip()
                    and not (lh.get("functions") or [])
                    and not str(lh.get("text") or "").strip()
                ):
                    run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('fill_previous_first')))
                    return
            hid = uuid.uuid4().hex[:8]
            default_trig = "start" if (h_type == "commands" and len(existing) == 0) else ""
            new_h = {
                "id": hid,
                "trigger": default_trig,
                "message_id": "",
                "functions": [],
                "text": "",
                "source": "",
                "entities": [],
                "rich_photos": [],
                "rich_documents": [],
                "replace_message": False,
                "show_in_menu": False,
                "command_description": "",
                "buttons": [],
            }
            def _upd(b):
                b.setdefault("handlers", {}).setdefault(h_type, []).append(new_h)
            self._update_bot(bot_id, _upd)
            self._bot_log(bot_id, "INFO", f"Created {h_type} trigger {hid}")
            self._reload_ui()
        self._show_templates_action_sheet(self._t('choose_trigger_type'), opts, _create_chosen)
