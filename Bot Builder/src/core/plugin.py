from ..meta.sdk import BasePlugin
from ..meta.base import MetaBaseMixin
from ..meta.ui.components import MetaComponentsMixin
from ..meta.ui.language import MetaLanguageMixin
from ..meta.ui.dialogs import MetaDialogsMixin
from ..meta.settings import MetaSettingsMixin
from ..meta.updates import MetaUpdatesMixin
from .core import BotCoreMixin
from ..settings import BotSettingsMixin
from ..ui import BotUiMixin
from ..components import BotComponentsMixin


class BotBuilderPlugin(
    BotCoreMixin,
    BotSettingsMixin,
    BotUiMixin,
    BotComponentsMixin,
    MetaBaseMixin,
    MetaComponentsMixin,
    MetaLanguageMixin,
    MetaDialogsMixin,
    MetaSettingsMixin,
    MetaUpdatesMixin,
    BasePlugin,
):
    pass
