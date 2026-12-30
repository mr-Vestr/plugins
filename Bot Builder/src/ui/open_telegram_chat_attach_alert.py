from ..core.deps import *

class _Bot_Ui_open_telegram_chat_attach_alert_25Mixin:
    def _open_telegram_chat_attach_alert(self, bot_id, msg_id):
        try:
            frag = get_last_fragment()
            act = frag.getParentActivity() if frag else None
            if not frag or not act:
                return False
            CAA = find_class("org.telegram.ui.Components.ChatAttachAlert")
            CAADel = find_class("org.telegram.ui.Components.ChatAttachAlert$ChatAttachViewDelegate")
            if CAA is None or CAADel is None:
                return False
            prov = frag.getResourceProvider() if hasattr(frag, "getResourceProvider") else None
            try:
                MC = find_class("org.telegram.messenger.MediaController")
                if MC is not None:
                    cur_all = getattr(MC, "allMediaAlbumEntry", None)
                    if cur_all is None or not getattr(cur_all, "photos", None):
                        MC.getInstance().loadGalleryPhotosAlbums(0)
            except Exception:
                pass
            alert = None
            for args in [
                (act, frag, False, False),
                (act, frag, False, False, prov),
                (act, frag),
            ]:
                try:
                    alert = CAA(*args)
                    break
                except Exception:
                    continue
            if alert is None:
                return False
            is_dismissing = [False]

            def _save_attached(p_paths, d_paths):
                if p_paths or d_paths:
                    def _upd(b):
                        for m in (b.get("messages") or []):
                            if str(m.get("id")) == str(msg_id):
                                if p_paths:
                                    m.setdefault("rich_photos", []).extend(p_paths)
                                if d_paths:
                                    m.setdefault("rich_documents", []).extend(d_paths)
                                break
                    self._update_bot(bot_id, _upd)
                    self._reload_ui()

            class _CADel(dynamic_proxy(CAADel)):
                def didPressedButton(self_d, *args):
                    is_dismissing[0] = True
                    p_paths = []
                    d_paths = []
                    try:
                        pl = alert.getPhotoLayout()
                        if pl is not None and hasattr(pl, "getSelectedPhotos"):
                            sel = pl.getSelectedPhotos()
                            if sel is not None:
                                it = sel.values().iterator()
                                while it.hasNext():
                                    entry = it.next()
                                    p = getattr(entry, "path", None)
                                    if p:
                                        p_paths.append(str(p))
                    except Exception:
                        pass
                    try:
                        dl = alert.getDocumentLayout() if hasattr(alert, "getDocumentLayout") else None
                        if dl is not None:
                            sf = None
                            if hasattr(dl, "getSelectedFiles"):
                                sf = dl.getSelectedFiles()
                            if sf is None:
                                try:
                                    sf = get_private_field(dl, "selectedFiles")
                                except Exception:
                                    sf = None
                            if sf is not None:
                                it = sf.keySet().iterator()
                                while it.hasNext():
                                    k = it.next()
                                    if k:
                                        d_paths.append(str(k))
                    except Exception:
                        pass
                    try:
                        run_on_ui_thread(lambda: alert.dismiss(True) if hasattr(alert, "dismiss") else None)
                    except Exception:
                        try:
                            alert.dismiss()
                        except Exception:
                            pass
                    _save_attached(p_paths, d_paths)
                def getRevealView(self_d):
                    return None
                def didSelectBot(self_d, user):
                    pass
                def onCameraOpened(self_d):
                    pass
                def needEnterComment(self_d):
                    return False
                def doOnCancel(self_d):
                    is_dismissing[0] = True
                def didSelectPhotos(self_d, *args):
                    pass
                def onSelectedItemsCountChanged(self_d, *args):
                    pass

            if not getattr(self, "_doc_layout_unblocked", False):
                self._doc_layout_unblocked = True
                try:
                    DocLayoutCls = find_class("org.telegram.ui.Components.ChatAttachAlertDocumentLayout")
                    if DocLayoutCls is not None:
                        class _UnblockDocsHook(MethodHook):
                            def after_hooked_method(self_h, param):
                                try:
                                    obj = param.thisObject
                                    if obj is not None:
                                        if hasattr(obj, "setOnlySelectImages"):
                                            obj.setOnlySelectImages(False)
                                        c_d = obj.getClass()
                                        while c_d is not None:
                                            for fld in c_d.getDeclaredFields():
                                                fn = str(fld.getName() or "").lower()
                                                if ("only" in fn and "image" in fn) or fn == "canselectonlyimagefiles":
                                                    try:
                                                        fld.setAccessible(True)
                                                        fld.setBoolean(obj, False)
                                                    except Exception:
                                                        pass
                                            c_d = c_d.getSuperclass()
                                except Exception:
                                    pass
                        for m in DocLayoutCls.getDeclaredMethods():
                            if str(m.getName()) in ("onShow", "loadFiles", "onMenuItemClick"):
                                try:
                                    self.hook_method(m, _UnblockDocsHook())
                                except Exception:
                                    pass
                except Exception:
                    pass
            try:
                if hasattr(alert, "setAllowEnterCaption"):
                    alert.setAllowEnterCaption(True)
            except Exception:
                pass
            try:
                DocDelCls2 = find_class("org.telegram.ui.Components.ChatAttachAlertDocumentLayout$DocumentSelectActivityDelegate")
                if DocDelCls2 is not None and hasattr(alert, "setDocumentsDelegate"):
                    class _AlertDocDel(dynamic_proxy(DocDelCls2)):
                        def didSelectFiles(self_dd, files, caption, captionEntities, fmessages, notify, scheduleDate, scheduleRepeatPeriod, effectId, invertMedia, payStars):
                            dp_list = []
                            try:
                                if files is not None:
                                    for i in range(int(files.size())):
                                        fp = files.get(i)
                                        if fp:
                                            dp_list.append(str(fp))
                            except Exception:
                                pass
                            _save_attached([], dp_list)
                        def didSelectPhotos(self_dd, photos, notify, scheduleDate, scheduleRepeatPeriod, payStars):
                            pp_list = []
                            try:
                                if photos is not None:
                                    for i in range(int(photos.size())):
                                        item = photos.get(i)
                                        p = getattr(item, "path", None)
                                        if p:
                                            pp_list.append(str(p))
                            except Exception:
                                pass
                            _save_attached(pp_list, [])
                        def startDocumentSelectActivity(self_dd):
                            pass
                        def startMusicSelectActivity(self_dd):
                            try:
                                alert.openAttachLayoutForType(jint(3))
                            except Exception:
                                pass
                    alert.setDocumentsDelegate(_AlertDocDel())
            except Exception:
                pass
            try:
                AudDelCls = find_class("org.telegram.ui.Components.ChatAttachAlertAudioLayout$AudioSelectDelegate")
                if AudDelCls is not None and hasattr(alert, "setAudioSelectDelegate"):
                    class _AlertAudDel(dynamic_proxy(AudDelCls)):
                        def didSelectAudio(self_ad, audios, caption, notify, scheduleDate, scheduleRepeatPeriod, effectId, invertMedia, payStars):
                            ap_list = []
                            try:
                                if audios is not None:
                                    for i in range(int(audios.size())):
                                        mo = audios.get(i)
                                        p = getattr(getattr(mo, "messageOwner", None), "attachPath", None)
                                        if not p and hasattr(mo, "getPath"):
                                            p = mo.getPath()
                                        if p:
                                            ap_list.append(str(p))
                            except Exception:
                                pass
                            _save_attached([], ap_list)
                    alert.setAudioSelectDelegate(_AlertAudDel())
            except Exception:
                pass
            alert.setDelegate(_CADel())
            try:
                alert.init()
            except Exception:
                pass
            try:
                pl = alert.getPhotoLayout()
                if pl is not None:
                    if hasattr(pl, "loadGalleryPhotos"):
                        pl.loadGalleryPhotos()
                    if hasattr(pl, "onShow"):
                        pl.onShow(None)
            except Exception:
                pass
            try:
                cls_a = alert.getClass()
                while cls_a is not None:
                    for fld in cls_a.getDeclaredFields():
                        fn = str(fld.getName() or "").lower()
                        if ("only" in fn and "image" in fn) or fn == "canselectonlyimagefiles":
                            try:
                                fld.setAccessible(True)
                                fld.setBoolean(alert, False)
                            except Exception:
                                pass
                    cls_a = cls_a.getSuperclass()
            except Exception:
                pass
            try:
                dl = alert.getDocumentLayout() if hasattr(alert, "getDocumentLayout") else None
                if dl is not None:
                    if hasattr(dl, "setOnlySelectImages"):
                        dl.setOnlySelectImages(False)
                    cls_d = dl.getClass()
                    while cls_d is not None:
                        for fld in cls_d.getDeclaredFields():
                            fn = str(fld.getName() or "").lower()
                            if ("only" in fn and "image" in fn) or fn == "canselectonlyimagefiles":
                                try:
                                    fld.setAccessible(True)
                                    fld.setBoolean(dl, False)
                                except Exception:
                                    pass
                        cls_d = cls_d.getSuperclass()
                    DocDelCls = find_class("org.telegram.ui.Components.ChatAttachAlertDocumentLayout$DocumentSelectActivityDelegate")
                    if DocDelCls is not None and hasattr(dl, "setDelegate"):
                        class _DocDel(dynamic_proxy(DocDelCls)):
                            def didSelectFiles(self_dd, files, caption, fobjects, notify, scheduleDate, *extra):
                                dp_list = []
                                try:
                                    if files is not None:
                                        for i in range(int(files.size())):
                                            fp = files.get(i)
                                            if fp:
                                                dp_list.append(str(fp))
                                except Exception:
                                    pass
                                try:
                                    run_on_ui_thread(lambda: alert.dismiss(True))
                                except Exception:
                                    try:
                                        alert.dismiss()
                                    except Exception:
                                        pass
                                _save_attached([], dp_list)
                            def didSelectPhotos(self_dd, *a):
                                pass
                            def startDocumentSelectActivity(self_dd):
                                pass
                            def startMusicSelectActivity(self_dd):
                                pass
                        dl.setDelegate(_DocDel())
            except Exception:
                pass
            alert.show()
            return True
        except Exception as e:
            self._plugin_log("ERROR", f"ChatAttachAlert error: {e}")
            return False
