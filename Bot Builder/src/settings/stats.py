from ..core.deps import *

class _Bot_Settings_stats_20Mixin:
    def create_stats_submenu(self):
        bots = self._load_bots()
        frag = get_last_fragment()
        ctx = frag.getParentActivity() if frag else None
        items = []
        if not bots:
            if ctx:
                items.append(Custom(view=self._create_empty_state_view(
                    ctx, self._t('no_bots'), None, None
                )))
            items.append(Text(
                text=self._t('bot_constructor'),
                icon='msg_bots',
                accent=True,
                create_sub_fragment=self.create_bots_submenu
            ))
            return items
        total = len(bots)
        active = sum(1 for b in bots if self._is_bot_running(b.get("id")))
        inactive = total - active
        all_users = sum(len(b.get("users") or {}) for b in bots)
        all_actions = sum(
            int(u.get("clicks", 0)) + int(u.get("commands", 0))
            for b in bots for u in (b.get("users") or {}).values()
        )
        if ctx:
            tiles = [
                (self._t('total_bots'), total),
                (self._t('active_bots'), active),
                (self._t('inactive_bots'), inactive),
                (self._t('total_users'), all_users),
                (self._t('total_actions'), all_actions),
            ]
            items.append(Custom(view=self._create_stats_tiles_block(ctx, self._t('overall_stats'), tiles)))
            items.append(Divider())
        for idx, bot in enumerate(bots):
            bid = bot.get("id")
            if ctx:
                card = self._create_bot_card_view(ctx, bot)
                if card:
                    items.append(Custom(view=card))
            items.append(Text(
                text=self._t('bot_stats'),
                icon='msg_stats',
                accent=True,
                create_sub_fragment=lambda b_id=bid: self.create_bot_stats_submenu(b_id)
            ))
            if idx < len(bots) - 1:
                items.append(Divider())
        return items
