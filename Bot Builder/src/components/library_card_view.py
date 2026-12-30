from ..core.deps import *

class _Bot_Ui_create_library_card_view_52Mixin:
    def _create_library_card_view(self, context, bot_id, lib_info):
        dp = AndroidUtilities.dp
        nm = lib_info["name"]
        ver = lib_info.get("version") or ""
        wrap = LinearLayout(context)
        wrap.setOrientation(LinearLayout.VERTICAL)
        try:
            wrap.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite))
        except Exception:
            pass
        row = LinearLayout(context)
        row.setOrientation(LinearLayout.HORIZONTAL)
        row.setGravity(Gravity.CENTER_VERTICAL)
        row.setPadding(dp(18), dp(14), dp(18), dp(12))
        mono_box = FrameLayout(context)
        try:
            mbg = GradientDrawable()
            mbg.setShape(GradientDrawable.RECTANGLE)
            mbg.setCornerRadius(dp(8))
            acc_c = Theme.getColor(Theme.key_featuredStickers_addButton)
            mbg.setColor((acc_c & 0x00FFFFFF) | 0x22000000)
            mono_box.setBackground(mbg)
        except Exception:
            pass
        mono_tv = TextView(context)
        mono_tv.setText((str(nm)[:1] or "?").upper())
        mono_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13.5)
        mono_tv.setTypeface(AndroidUtilities.bold())
        mono_tv.setGravity(Gravity.CENTER)
        try:
            mono_tv.setTextColor(Theme.getColor(Theme.key_featuredStickers_addButton))
        except Exception:
            pass
        mono_box.addView(mono_tv, LayoutHelper.createFrame(-1, -1, Gravity.CENTER))
        row.addView(mono_box, LayoutHelper.createLinear(28, 28, Gravity.CENTER_VERTICAL, 0, 0, 12, 0))
        name_tv = TextView(context)
        name_tv.setText(str(nm))
        name_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 16)
        name_tv.setTypeface(AndroidUtilities.bold())
        try:
            name_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText))
        except Exception:
            pass
        name_tv.setSingleLine(True)
        name_tv.setEllipsize(TextUtils.TruncateAt.END)
        row.addView(name_tv, LayoutHelper.createLinear(0, -2, 1.0, Gravity.CENTER_VERTICAL, 0, 0, 10, 0))
        ver_tv = TextView(context)
        ver_tv.setText(f"v{ver}" if ver else self._t('lib_unknown_ver'))
        ver_tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11.5)
        try:
            ver_tv.setTypeface(Typeface.MONOSPACE)
        except Exception:
            pass
        ver_tv.setPadding(dp(8), dp(3), dp(8), dp(3))
        ver_tv.setSingleLine(True)
        try:
            vbg = GradientDrawable()
            vbg.setShape(GradientDrawable.RECTANGLE)
            vbg.setCornerRadius(dp(6))
            vbg.setColor(Theme.getColor(Theme.key_windowBackgroundGray))
            ver_tv.setBackground(vbg)
            ver_tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText))
        except Exception:
            pass
        row.addView(ver_tv, LayoutHelper.createLinear(-2, -2, Gravity.CENTER_VERTICAL))
        wrap.addView(row, LayoutHelper.createLinear(-1, -2))
        hl = View(context)
        try:
            hl.setBackgroundColor(Theme.getColor(Theme.key_divider))
        except Exception:
            hl.setBackgroundColor(Color.parseColor("#20000000"))
        wrap.addView(hl, LayoutHelper.createLinear(-1, 1, 20, 0, 0, 0))
        return wrap
