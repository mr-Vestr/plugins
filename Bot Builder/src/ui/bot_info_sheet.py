from ..core.deps import *

class _Bot_Ui_show_bot_info_sheet_9Mixin:
    def _show_bot_info_sheet(self, bot):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        hs = bot.get("handlers") or {}
        created_ts = float(bot.get("created_at") or 0)
        created_s = datetime.fromtimestamp(created_ts).strftime("%Y-%m-%d %H:%M:%S") if created_ts else "-"
        info_lines = [
            f"ID: {bot.get('tg_id', '-')}",
            f"Name: {bot.get('name', '-')}",
            f"Username: @{bot.get('username', '-')}",
            f"Description: {bot.get('description') or self._t('no_description')}",
            f"Token: {bot.get('token', '-')}",
            f"Created: {created_s}",
        ]
        body_txt = "\n".join("• " + line for line in info_lines)
        def on_close(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
        sheet, _, _ = self._info_sheet(
            act, frag,
            self._t('bot_info_title'),
            f"@{bot.get('username', '')}",
            body=body_txt,
            button_text=self._t('close'),
            on_button=on_close
        )
