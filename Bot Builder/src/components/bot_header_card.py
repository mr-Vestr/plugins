from ..core.deps import *

class _Bot_Ui_create_bot_header_card_10Mixin:
    def _create_bot_header_card(self, context, bot, show_side_buttons=False):
        dp = AndroidUtilities.dp
        outer = FrameLayout(context)
        box = LinearLayout(context)
        box.setOrientation(LinearLayout.VERTICAL)
        box.setGravity(Gravity.CENTER)
        box.setPadding(dp(20), dp(16), dp(20), dp(12))
        circle = self._create_bot_avatar_view(context, bot, 96)
        box.addView(circle, LayoutHelper.createLinear(96, 96, Gravity.CENTER, 0, 0, 0, 12))
        name_tv = TextView(context)
        name_tv.setText(str(bot.get("name") or "Bot"))
        name_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20)
        name_tv.setTypeface(AndroidUtilities.bold())
        name_tv.setGravity(Gravity.CENTER)
        name_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        box.addView(name_tv, LayoutHelper.createLinear(-1, -2, 0, 0, 0, 4))
        desc = bot.get("description") or self._t('no_description')
        desc_tv = TextView(context)
        desc_tv.setText(str(desc))
        desc_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
        desc_tv.setGravity(Gravity.CENTER)
        desc_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        box.addView(desc_tv, LayoutHelper.createLinear(-1, -2))
        if show_side_buttons:
            box.addView(self._create_bot_controls_view(context, bot.get("id")), LayoutHelper.createLinear(-1, -2, 0, 12, 0, 0))
        outer.addView(box, LayoutHelper.createFrame(-1, -2))
        if show_side_buttons:
            info_btn = self._make_circle_icon_btn(context, 'msg_info', lambda b=bot: self._show_bot_info_sheet(b))
            info_btn.setTag("bb_tour_info")
            outer.addView(info_btn, LayoutHelper.createFrame(42, 42, Gravity.LEFT | Gravity.TOP, 16, 16, 0, 0))
            edit_tok_btn = self._make_circle_icon_btn(context, 'msg_edit', lambda bid=bot.get("id"): self._show_change_bot_token_dialog(bid))
            edit_tok_btn.setTag("bb_tour_token")
            outer.addView(edit_tok_btn, LayoutHelper.createFrame(42, 42, Gravity.LEFT | Gravity.TOP, 16, 66, 0, 0))
            b_uname = str(bot.get("username") or "").lstrip("@").strip()
            b_tok = str(bot.get("token") or "").strip()
            if b_uname or b_tok:
                def _on_open_bot_click(u=b_uname, tok=b_tok, bid=bot.get("id")):
                    if u:
                        _open_url_in_telegram(f"https://t.me/{u}")
                        return
                    def _fetch_and_open():
                        try:
                            me = self._tg_api_get(tok, "getMe", timeout=6)
                            if isinstance(me, dict) and me.get("username"):
                                un = str(me.get("username"))
                                self._update_bot(bid, lambda b: b.update({"username": un, "name": me.get("first_name") or b.get("name")}))
                                run_on_ui_thread(lambda: _open_url_in_telegram(f"https://t.me/{un}"))
                                return
                        except Exception:
                            pass
                        run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('err_invalid_token')))
                    threading.Thread(target=_fetch_and_open, daemon=True).start()
                open_btn = self._make_circle_icon_btn(context, 'msg_openin', _on_open_bot_click)
                open_btn.setTag("bb_tour_open")
                outer.addView(open_btn, LayoutHelper.createFrame(42, 42, Gravity.RIGHT | Gravity.TOP, 0, 16, 16, 0))
        return outer
