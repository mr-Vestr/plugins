from ..core.deps import *

class _Bot_Ui_show_step_python_info_sheet_27Mixin:
    def _show_step_python_info_sheet(self):
        frag = get_last_fragment()
        act = frag.getParentActivity() if frag else None
        if not act:
            return
        dp = AndroidUtilities.dp
        body_txt = self._t('python_step_info_body')
        sheet, outer, _ = self._picker_sheet_container(
            act, frag,
            self._t('python_step_info_title'),
            self._t('python_step_info_subtitle'),
            None,
            True
        )
        dark_container, dark_lp = self._picker_body_block(
            act, body_txt, max_height_dp=420, show_scrollbar=True
        )
        try:
            dm = act.getResources().getDisplayMetrics()
            max_px = min(int(dm.heightPixels * 0.50), dp(420))
            dark_lp.height = max_px
        except Exception:
            dark_lp.height = dp(360)
        outer.addView(dark_container, dark_lp)
        def on_close(v=None):
            try:
                sheet.dismiss()
            except Exception:
                pass
        outer.addView(
            self._picker_button(act, self._t('close'), on_close),
            LayoutHelper.createLinear(-1, -2, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD, PICKER_BUTTON_PAD_H, 16)
        )
        self._picker_show_animated(sheet, outer)
