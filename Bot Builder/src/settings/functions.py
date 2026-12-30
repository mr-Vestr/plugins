from ..core.deps import *

class _Bot_Settings_functions_9Mixin:
    def create_functions_submenu(self, bot_id):
        self._current_bot_id = bot_id
        bot = self._get_bot(bot_id)
        if not bot:
            return []
        fns = bot.get("functions") or []
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not fns:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_processors'), self._t('create_processor'),
                    lambda b=bot_id: self._create_new_function(b)
                )))
            return items
        items.append(Text(
            text=self._t('create_processor'),
            icon='msg_add',
            accent=True,
            on_click=lambda c, b=bot_id: self._create_new_function(b)
        ))
        items.append(Divider())
        for idx, fn in enumerate(fns):
            fid = fn.get("id")
            fname = str(fn.get("name") or self._t('default_function_name', n=idx + 1))
            scount = len(fn.get("steps") or [])
            items.append(Header(text=f"{fname} ({scount})"))
            items.append(Text(
                text=self._t('edit_processor'),
                icon='msg_edit',
                create_sub_fragment=lambda b=bot_id, f_id=fid: self.create_function_edit_submenu(b, f_id, None)
            ))
            items.append(Text(
                text=self._t('delete_processor'),
                icon='msg_delete',
                red=True,
                on_click=lambda c, b=bot_id, f_id=fid, nm=fname: self._confirm_delete_function(b, f_id, nm)
            ))
            if idx < len(fns) - 1:
                items.append(Divider())
        return items
