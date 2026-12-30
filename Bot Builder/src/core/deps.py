from ..meta.sdk import *
from ..meta.cfg import (
    PLUGIN_ID, PLUGIN_NAME, PLUGIN_DESCRIPTION, PLUGIN_AUTHOR,
    PLUGIN_VERSION, PLUGIN_MIN_VERSION, PLUGIN_ICON, META_VERSION,
    PREFS_NAME, STICKER_TAG, cfg, cfgbool, cfgint, cfglist, cfgdict, meta_log,
)
from ..meta.lang import (
    LANG, t, _get_lang, _get_context, PLUGIN_LANG_CODES, PLUGIN_LANG_LABELS,
    LANG_FALLBACK_CHAINS, _lang_has_key, _lang_fallback_chain,
)
from ..meta.badges import *
from ..meta.ui.components import (
    PICKER_PAD_H, PICKER_BUTTON_PAD_H, PICKER_BUTTON_TOP_PAD,
    _safe_ripple, _safe_ripple_class,
)
def _elyx_load_asset(name):
    try:
        from elyx import assets as _elyx_assets
        _asset = None
        for _key in (name, os.path.splitext(name)[0]):
            try:
                _get = getattr(_elyx_assets, "get", None)
                if callable(_get):
                    _asset = _get(_key)
            except Exception:
                _asset = None
            if _asset is None:
                try:
                    _asset = _elyx_assets[_key]
                except Exception:
                    _asset = None
            if _asset is None:
                try:
                    _asset = getattr(_elyx_assets, _key, None)
                except Exception:
                    _asset = None
            if _asset is not None:
                break
        if _asset is not None:
            for _method in ("content_string", "content_bytes", "content"):
                _fn = getattr(_asset, _method, None)
                if callable(_fn):
                    try:
                        _val = _fn()
                        if isinstance(_val, bytes):
                            return _val.decode("utf-8")
                        if isinstance(_val, str):
                            return _val
                    except Exception:
                        pass
    except Exception:
        pass
    try:
        _root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _p = os.path.join(_root, "assets", name)
        with open(_p, "r", encoding="utf-8") as _f:
            return _f.read()
    except Exception:
        return ""

_BB_CUSTOM_WORKER_SOURCE = _elyx_load_asset("bb_custom_worker.py.txt")

import zipfile, shutil, re, uuid, ssl, http.client, html as _html
from datetime import datetime, timedelta
from ui.settings import Custom
from android.text import TextUtils
from android.graphics import PorterDuff, BitmapFactory
from android.graphics.drawable import BitmapDrawable
from org.telegram.ui.Components import ShareAlert, EditTextBoldCursor
from org.telegram.ui import ChatActivity
import os, threading, time, json, urllib.request
from base_plugin import BasePlugin, MenuItemData, MenuItemType, HookResult, HookStrategy, MethodHook
from ui.settings import Divider, Header, Input, Switch, Text, Selector
from android_utils import run_on_ui_thread, OnClickListener, copy_to_clipboard, log
from java import dynamic_proxy, jclass, jarray, jint, jlong
from ui.bulletin import BulletinHelper
from java.io import File, FileOutputStream
from client_utils import get_last_fragment, get_account_instance, get_messages_controller
from com.exteragram.messenger.plugins import PluginsController, PluginsConstants
from com.exteragram.messenger.plugins.ui import PluginSettingsActivity
from hook_utils import find_class, get_private_field
from java.lang import Runnable, Long, String
from file_utils import get_cache_dir
from java.util import Locale
from ui.alert import AlertDialogBuilder
from android.graphics.drawable import GradientDrawable, LayerDrawable, PaintDrawable, RippleDrawable
from android.net import Uri
from android.text import SpannableString, SpannableStringBuilder
from android.text.style import StrikethroughSpan, URLSpan, StyleSpan, UnderlineSpan, ForegroundColorSpan
from android.text.method import LinkMovementMethod
from android.view import View, Gravity, MotionEvent
from android.graphics import Color, Typeface
from android.content.res import ColorStateList
from android.content import Intent, ClipData
from android.widget import LinearLayout, TextView, ScrollView, FrameLayout, ImageView, HorizontalScrollView, ProgressBar
from androidx.core.widget import NestedScrollView
from android.util import TypedValue
from org.telegram.ui import LaunchActivity
from org.telegram.messenger.browser import Browser
from org.telegram.ui.Gifts import GiftSheet
from org.telegram.ui.ActionBar import BottomSheet, Theme
from org.telegram.ui.Components import LayoutHelper, UItem, BackupImageView, CheckBox2
from org.telegram.messenger import ApplicationLoader, AndroidUtilities, LocaleController, Utilities, ImageLocation, MediaDataController, UserConfig, MessagesController
from org.telegram.messenger import R as R_tg
from org.telegram.tgnet import TLRPC


try:
    from android_utils import Callback
except ImportError:
    class Callback(dynamic_proxy(Utilities.Callback)):
        def __init__(self, fn):
            super().__init__()
            self._fn = fn
        def run(self, arg):
            self._fn(arg)
try:
    from android_utils import OnClickListener
except ImportError:
    class OnClickListener(dynamic_proxy(View.OnClickListener)):
        def __init__(self, fn):
            super().__init__()
            self._fn = fn
        def onClick(self, v):
            self._fn(v)
try:
    from com.exteragram.messenger.plugins.models import HeaderSetting
except ImportError:
    HeaderSetting = None

def _bb_safe_archive_path(root, member):
    member = str(member or "").replace("\\", "/")
    if not member or member.startswith("/") or re.match(r"^[A-Za-z]:", member):
        raise ValueError("Unsafe archive member path")
    parts = member.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("Unsafe archive member path")
    root_abs = os.path.abspath(root)
    dest = os.path.abspath(os.path.join(root_abs, *parts))
    if os.path.commonpath((root_abs, dest)) != root_abs:
        raise ValueError("Archive member escapes destination")
    return dest
    
import weakref as _badge_weakref
__all__ = [name for name in globals() if not name.startswith("__")]
