from ..core.deps import *

class _Bot_Ui_create_users_table_view_71Mixin:
    def _create_users_table_view(self, context, users_dict, bot_id=None, user_columns=None):
        dp = AndroidUtilities.dp
        wrap = LinearLayout(context)
        wrap.setOrientation(LinearLayout.VERTICAL)
        wrap.setPadding(dp(12), dp(12), dp(12), dp(12))
        try:
            bg = GradientDrawable()
            bg.setShape(GradientDrawable.RECTANGLE)
            bg.setCornerRadius(dp(18))
            bg.setColor(Theme.getColor(Theme.key_windowBackgroundWhite))
            wrap.setBackground(bg)
        except Exception:
            pass
        if not users_dict:
            empty = TextView(context)
            empty.setText(self._t('no_users'))
            empty.setGravity(Gravity.CENTER)
            empty.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14)
            empty.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
            wrap.addView(empty, LayoutHelper.createLinear(-1, -2, 0, 12, 0, 12))
            return wrap
        hscroll = HorizontalScrollView(context)
        table = LinearLayout(context)
        table.setOrientation(LinearLayout.VERTICAL)
        custom_cols = list(user_columns or [])
        cols = [
            (self._t('col_num'), 36),
            (self._t('col_id'), 100),
            (self._t('col_username'), 110),
            (self._t('col_name'), 120),
            (self._t('col_clicks'), 64),
            (self._t('col_commands'), 74),
        ] + [(str(c), 110) for c in custom_cols]
        def _make_row(values, bold=False, uid_key=None):
            r = LinearLayout(context)
            r.setOrientation(LinearLayout.HORIZONTAL)
            r.setPadding(dp(4), dp(6), dp(4), dp(6))
            for col_idx, (val, (col_name, w)) in enumerate(zip(values, cols)):
                tv = TextView(context)
                tv.setText(str(val))
                tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13)
                if bold:
                    tv.setTypeface(AndroidUtilities.bold())
                    try:
                        tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader))
                    except Exception:
                        pass
                    if col_idx >= 6 and bot_id:
                        tv.setClickable(True)
                        tv.setFocusable(True)
                        tv.setOnClickListener(OnClickListener(lambda v, b=bot_id, cn=col_name: self._show_column_input_sheet(b, old_name=cn)))
                elif col_idx >= 6 and bot_id and uid_key:
                    try:
                        tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueHeader))
                    except Exception:
                        pass
                    tv.setClickable(True)
                    tv.setFocusable(True)
                    tv.setOnClickListener(OnClickListener(lambda v, b=bot_id, uk=uid_key, cn=col_name: self._edit_user_cell_dialog(b, uk, cn)))
                else:
                    try:
                        tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
                    except Exception:
                        pass
                tv.setSingleLine(True)
                tv.setEllipsize(TextUtils.TruncateAt.END)
                r.addView(tv, LayoutHelper.createLinear(w, -2, 0, 0, 8, 0))
            return r
        table.addView(_make_row([c[0] for c in cols], bold=True))
        for idx, (u_key, u) in enumerate(users_dict.items(), 1):
            uname = f"@{u.get('username')}" if u.get('username') else "-"
            udata = u.get("data") or {}
            row_vals = [
                idx,
                u.get("id", ""),
                uname,
                u.get("name", ""),
                u.get("clicks", 0),
                u.get("commands", 0),
            ] + [udata.get(c, "-") for c in custom_cols]
            table.addView(_make_row(row_vals, bold=False, uid_key=u_key))
        hscroll.addView(table)
        wrap.addView(hscroll, LayoutHelper.createLinear(-1, -2))
        return wrap
