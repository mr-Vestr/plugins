from ..core.deps import *

class _Bot_Ui_show_message_picker_sheet_20Mixin:
    def _show_message_picker_sheet(self, bot_id, empty_label, on_select):
        bot = self._get_bot(bot_id)
        if not bot:
            return
        msgs = bot.get("messages") or []
        opts = []
        ids = []
        if empty_label is not None:
            opts.append((empty_label, "", "×"))
            ids.append("")
        for m_idx, m in enumerate(msgs, 1):
            mname = str(m.get("name") or m.get("id"))
            mprev = str(m.get("text") or "").replace("\n", " ").strip()
            if len(mprev) > 24:
                mprev = mprev[:24] + "..."
            opts.append((mname, mprev, str(m_idx)))
            ids.append(str(m.get("id")))
        self._show_templates_action_sheet(self._t('selected_message'), opts, lambda idx: on_select(ids[idx]))
