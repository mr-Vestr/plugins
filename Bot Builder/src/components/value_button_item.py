from ..core.deps import *

class _Bot_Ui_create_value_button_item_15Mixin:
    def _create_value_button_item(self, title, value, icon_name, on_click, on_long_click=None, need_divider=True, fallback_text=None, link_alias=None):
        try:
            frag = get_last_fragment()
            ctx = frag.getParentActivity() if frag else None
            TextCellCls = find_class("org.telegram.ui.Cells.TextCell")
            if ctx is not None and TextCellCls is not None:
                cell = TextCellCls(ctx)
                try:
                    cell.setClickable(True)
                    cell.setFocusable(True)
                    cell.setBackgroundColor(Color.TRANSPARENT)
                    sel_color = Theme.getColor(Theme.key_listSelector)
                    ripple = Theme.createSelectorDrawable(sel_color, 2)
                    try:
                        cell.setForeground(ripple)
                    except Exception:
                        cell.setBackground(ripple)
                except Exception:
                    pass
                icon_res = getattr(R_tg.drawable, icon_name, 0) if icon_name else 0
                if icon_res:
                    cell.setTextAndValueAndIcon(str(title), str(value), jint(icon_res), bool(need_divider))
                else:
                    cell.setTextAndValue(str(title), str(value), bool(need_divider))
                try:
                    cell.setColors(Theme.key_windowBackgroundWhiteGrayIcon, Theme.key_windowBackgroundWhiteBlackText)
                except Exception:
                    pass
                if on_click:
                    cell.setOnClickListener(OnClickListener(lambda v=None: on_click(v)))
                if on_long_click:
                    OnLongClickCls = find_class("android.view.View$OnLongClickListener")
                    if OnLongClickCls is not None:
                        class _ValBtnLongClick(dynamic_proxy(OnLongClickCls)):
                            def onLongClick(self_lc, v):
                                try:
                                    on_long_click(v)
                                except Exception:
                                    pass
                                return True
                        cell.setOnLongClickListener(_ValBtnLongClick())
                return Custom(view=cell)
        except Exception:
            pass
        kw = dict(text=(fallback_text if fallback_text is not None else f"{title} — {value}"), icon=icon_name, on_click=on_click)
        if on_long_click is not None:
            kw["on_long_click"] = on_long_click
        if link_alias is not None:
            kw["link_alias"] = link_alias
        return Text(**kw)
