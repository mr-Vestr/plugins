import zlib
from ..core.deps import *

class _Bot_Ui_bot_user_chat_71Mixin:
    def _vchat_log(self, level, msg):
        return

    def _get_chat_io_lock(self):
        lk = getattr(self, "_vchat_io_lock", None)
        if lk is None:
            lk = threading.Lock()
            self._vchat_io_lock = lk
        return lk

    def _delete_all_bot_chats(self, bot_id):
        try:
            chats_dir = os.path.join(self._get_bot_dir(bot_id), "chats")
            if os.path.isdir(chats_dir):
                shutil.rmtree(chats_dir, ignore_errors=True)
            mp_map = getattr(self, "_vchat_media_paths", None)
            if isinstance(mp_map, dict) and chats_dir:
                _prefix = os.path.normcase(os.path.abspath(chats_dir))
                for k in list(mp_map.keys()):
                    try:
                        vp = str(mp_map.get(k) or "")
                        if vp and os.path.normcase(os.path.abspath(vp)).startswith(_prefix):
                            mp_map.pop(k, None)
                    except Exception:
                        pass
            run_on_ui_thread(lambda: BulletinHelper.show_info(self._t('chat_all_deleted')))
        except Exception:
            pass

    def _toggle_bot_save_chats(self, bot_id, val):
        try:
            enabled = bool(val)
            self._update_bot(bot_id, lambda b: b.update({"save_chats": enabled}))
            if not enabled:
                def _ask_del():
                    try:
                        frag = get_last_fragment()
                        act = frag.getParentActivity() if frag else None
                        if not act:
                            return
                        builder = AlertDialogBuilder(act)
                        builder.set_title(self._t('save_chats_delete_title'))
                        builder.set_message(self._t('save_chats_delete_msg'))
                        def on_yes(d, w):
                            try:
                                d.dismiss()
                            except Exception:
                                pass
                            self._delete_all_bot_chats(bot_id)
                        builder.set_positive_button(self._t('save'), lambda d, w: d.dismiss())
                        builder.set_negative_button(self._t('delete'), on_yes)
                        try:
                            builder.make_button_red(AlertDialogBuilder.BUTTON_NEGATIVE)
                        except Exception:
                            pass
                        builder.show()
                    except Exception:
                        pass
                run_on_ui_thread(_ask_del)
        except Exception:
            pass

    def _get_chat_history_path(self, bot_id, uid):
        d = os.path.join(self._get_bot_dir(bot_id), "chats")
        os.makedirs(d, exist_ok=True)
        safe_uid = re.sub(r"[^0-9A-Za-z_-]", "_", str(uid))
        return os.path.join(d, f"{safe_uid}.jsonl")

    def _extract_incoming_chat_text(self, msg):
        if not isinstance(msg, dict):
            return ""
        txt = msg.get("text")
        if txt:
            return str(txt)
        cap = msg.get("caption")
        media_tag = ""
        if msg.get("photo"):
            media_tag = f"[{self._t('chat_media_photo')}]"
        elif msg.get("video"):
            media_tag = f"[{self._t('chat_media_video')}]"
        elif msg.get("video_note"):
            media_tag = f"[{self._t('chat_media_video_note')}]"
        elif msg.get("voice"):
            media_tag = f"[{self._t('chat_media_voice')}]"
        elif msg.get("audio"):
            media_tag = f"[{self._t('chat_media_audio')}]"
        elif msg.get("document"):
            fname = (msg.get("document") or {}).get("file_name") or ""
            doc_lbl = self._t('chat_media_document')
            media_tag = f"[{doc_lbl}: {fname}]" if fname else f"[{doc_lbl}]"
        elif msg.get("sticker"):
            emo = (msg.get("sticker") or {}).get("emoji") or ""
            media_tag = f"[{self._t('chat_media_sticker')} {emo}]".strip()
        elif msg.get("animation"):
            media_tag = "[GIF]"
        elif msg.get("location"):
            media_tag = f"[{self._t('chat_media_location')}]"
        elif msg.get("contact"):
            media_tag = f"[{self._t('chat_media_contact')}]"
        elif msg.get("poll"):
            q = str((msg.get("poll") or {}).get("question") or "").strip()
            poll_lbl = self._t('chat_media_poll')
            media_tag = f"[{poll_lbl}: {q}]" if q else f"[{poll_lbl}]"
        elif msg.get("checklist"):
            t = str((msg.get("checklist") or {}).get("title") or "").strip()
            cl_lbl = self._t('chat_media_checklist')
            media_tag = f"[{cl_lbl}: {t}]" if t else f"[{cl_lbl}]"
        elif msg.get("dice"):
            em = str((msg.get("dice") or {}).get("emoji") or "🎲")
            val = (msg.get("dice") or {}).get("value")
            media_tag = f"{em} ({val})" if val is not None else em
        elif msg.get("venue"):
            v = msg.get("venue") or {}
            media_tag = f"[{self._t('chat_media_venue')}: {v.get('title') or v.get('address') or ''}]".strip()
        elif msg.get("game"):
            g = msg.get("game") or {}
            media_tag = f"[{self._t('chat_media_game')}: {g.get('title') or ''}]".strip()
        elif msg.get("story"):
            media_tag = f"[{self._t('chat_media_story')}]"
        elif msg.get("gift") or msg.get("unique_gift"):
            media_tag = f"[{self._t('chat_media_gift')}]"
        elif msg.get("paid_media"):
            media_tag = f"[{self._t('chat_media_paid_media')}]"
        elif msg.get("rich_message"):
            rm = msg.get("rich_message") or {}
            def _rm_text(obj, depth=0):
                if obj is None or depth > 6:
                    return ""
                if isinstance(obj, str):
                    s = re.sub(r"<br\s*/?>", "\n", obj, flags=re.IGNORECASE)
                    s = re.sub(r"</p\s*>", "\n", s, flags=re.IGNORECASE)
                    s = re.sub(r"<[^>]+>", "", s)
                    return _html.unescape(s).strip()
                if isinstance(obj, list):
                    parts = [_rm_text(x, depth + 1) for x in obj]
                    return "\n".join(p for p in parts if p)
                if isinstance(obj, dict):
                    for k in ("html", "markdown", "text", "caption", "value", "title"):
                        if obj.get(k):
                            t = _rm_text(obj.get(k), depth + 1)
                            if t:
                                return t
                    for k in ("blocks", "items", "parts", "elements", "content", "children", "rows", "cells"):
                        if obj.get(k):
                            t = _rm_text(obj.get(k), depth + 1)
                            if t:
                                return t
                return ""
            extracted_rm = _rm_text(rm).strip()
            if not extracted_rm and hasattr(self, "_vchat_log"):
                try:
                    pass
                except Exception:
                    pass
            media_tag = extracted_rm or f"[{self._t('chat_media_message')}]"
        if media_tag and cap:
            return f"{media_tag}\n{cap}"
        return media_tag or str(cap or "")

    def _download_and_append_incoming_media(self, bot_id, token, chat_id, msg, fallback_text, msg_id=None, reply_to=None, reply_text=None, ts=None, entities=None, direction="in"):
        def _bg():
            m_type = None
            m_path = None
            m_meta = {}
            try:
                file_id = None
                file_uid = None
                ext = ".bin"
                cap = str(msg.get("caption") or "").strip()
                if msg.get("photo") and isinstance(msg.get("photo"), list):
                    ph = msg["photo"][-1]
                    if isinstance(ph, dict):
                        file_id = ph.get("file_id")
                        file_uid = ph.get("file_unique_id")
                        m_type = "photo"
                        ext = ".jpg"
                        m_meta = {"w": int(ph.get("width") or 800), "h": int(ph.get("height") or 800), "caption": cap}
                elif isinstance(msg.get("sticker"), dict):
                    st = msg["sticker"]
                    file_id = st.get("file_id")
                    file_uid = st.get("file_unique_id")
                    m_type = "sticker"
                    if st.get("is_animated"):
                        ext = ".tgs"
                        mime = "application/x-tgsticker"
                    elif st.get("is_video"):
                        ext = ".webm"
                        mime = "video/webm"
                    else:
                        ext = ".webp"
                        mime = "image/webp"
                    m_meta = {"emoji": str(st.get("emoji") or ""), "mime": mime}
                elif isinstance(msg.get("animation"), dict):
                    an = msg["animation"]
                    file_id = an.get("file_id")
                    file_uid = an.get("file_unique_id")
                    m_type = "gif"
                    ext = ".mp4"
                    m_meta = {"mime": str(an.get("mime_type") or "video/mp4"), "caption": cap, "filename": str(an.get("file_name") or "animation.mp4")}
                elif isinstance(msg.get("video_note"), dict):
                    vn = msg["video_note"]
                    file_id = vn.get("file_id")
                    file_uid = vn.get("file_unique_id")
                    m_type = "video_note"
                    ext = ".mp4"
                    m_meta = {"mime": "video/mp4", "duration": int(vn.get("duration") or 0), "w": int(vn.get("length") or 384), "h": int(vn.get("length") or 384), "size": int(vn.get("file_size") or 0)}
                elif isinstance(msg.get("video"), dict):
                    vd = msg["video"]
                    file_id = vd.get("file_id")
                    file_uid = vd.get("file_unique_id")
                    m_type = "video"
                    ext = ".mp4"
                    m_meta = {"mime": str(vd.get("mime_type") or "video/mp4"), "caption": cap, "duration": int(vd.get("duration") or 0), "w": int(vd.get("width") or 640), "h": int(vd.get("height") or 640), "size": int(vd.get("file_size") or 0)}
                elif isinstance(msg.get("voice"), dict):
                    vc = msg["voice"]
                    file_id = vc.get("file_id")
                    file_uid = vc.get("file_unique_id")
                    m_type = "voice"
                    ext = ".ogg"
                    m_meta = {"mime": str(vc.get("mime_type") or "audio/ogg"), "duration": int(vc.get("duration") or 0), "size": int(vc.get("file_size") or 0), "caption": cap}
                elif isinstance(msg.get("audio"), dict):
                    au = msg["audio"]
                    file_id = au.get("file_id")
                    file_uid = au.get("file_unique_id")
                    m_type = "audio"
                    ext = ".mp3"
                    m_meta = {"mime": str(au.get("mime_type") or "audio/mpeg"), "duration": int(au.get("duration") or 0), "title": str(au.get("title") or ""), "performer": str(au.get("performer") or ""), "filename": str(au.get("file_name") or ""), "size": int(au.get("file_size") or 0), "caption": cap}
                elif isinstance(msg.get("document"), dict):
                    dc = msg["document"]
                    file_id = dc.get("file_id")
                    file_uid = dc.get("file_unique_id")
                    fname = str(dc.get("file_name") or "file.bin")
                    m_type = "document"
                    ext = os.path.splitext(fname)[1] or ".bin"
                    m_meta = {"mime": str(dc.get("mime_type") or "application/octet-stream"), "filename": fname, "size": int(dc.get("file_size") or 0), "caption": cap}
                elif isinstance(msg.get("location"), dict):
                    lc = msg["location"]
                    m_type = "geo"
                    m_meta = {"lat": float(lc.get("latitude") or 0.0), "lon": float(lc.get("longitude") or 0.0)}
                elif isinstance(msg.get("contact"), dict):
                    ct = msg["contact"]
                    m_type = "contact"
                    m_meta = {"phone": str(ct.get("phone_number") or ""), "first_name": str(ct.get("first_name") or ""), "last_name": str(ct.get("last_name") or "")}
                elif isinstance(msg.get("poll"), dict):
                    pl = msg["poll"]
                    m_type = "poll"
                    opts = []
                    for o in (pl.get("options") or []):
                        if isinstance(o, dict) and o.get("text"):
                            opts.append({"text": str(o.get("text")), "voters": int(o.get("voter_count") or 0)})
                    m_meta = {
                        "question": str(pl.get("question") or self._t('chat_media_poll')),
                        "options": opts,
                        "multiple": bool(pl.get("allows_multiple_answers", False)),
                        "quiz": (str(pl.get("type") or "") == "quiz"),
                        "public_voters": (not bool(pl.get("is_anonymous", True))),
                        "closed": bool(pl.get("is_closed", False)),
                        "total_voters": int(pl.get("total_voter_count") or 0),
                    }
                elif isinstance(msg.get("checklist"), dict):
                    cl = msg["checklist"]
                    m_type = "todo"
                    items_c = []
                    for idx_t, it in enumerate((cl.get("tasks") or []), start=1):
                        if isinstance(it, dict):
                            items_c.append({
                                "id": int(it.get("id") or idx_t),
                                "text": str(it.get("text") or ""),
                                "done": bool(it.get("completion_date")),
                            })
                    m_meta = {
                        "title": str(cl.get("title") or self._t('chat_media_checklist')),
                        "items": items_c,
                        "others_can_append": bool(cl.get("others_can_add_tasks", False)),
                        "others_can_complete": bool(cl.get("others_can_mark_tasks_as_done", False)),
                    }

                grouped_id = None
                mg_raw = msg.get("media_group_id")
                if mg_raw:
                    try:
                        grouped_id = int(mg_raw) & 0x7FFFFFFFFFFFFFFF
                    except Exception:
                        grouped_id = zlib.crc32(str(mg_raw).encode("utf-8")) & 0x7FFFFFFF

                if file_id and token:
                    try:
                        media_dir = os.path.join(self._get_bot_dir(bot_id), "chats", "media")
                        os.makedirs(media_dir, exist_ok=True)
                        safe_id = re.sub(r"[^0-9A-Za-z_-]", "_", str(file_uid or file_id)[:40])
                        dest = os.path.join(media_dir, f"{safe_id}{ext}")
                        if not os.path.isfile(dest) or os.path.getsize(dest) == 0:
                            import urllib.request
                            last_err = None
                            for attempt in range(3):
                                try:
                                    gf = self._tg_api_post(token, "getFile", {"file_id": str(file_id)}, timeout=20)
                                    fp = gf.get("file_path") if isinstance(gf, dict) else None
                                    if fp:
                                        url = f"https://api.telegram.org/file/bot{token}/{fp}"
                                        with urllib.request.urlopen(url, timeout=30) as resp:
                                            data = resp.read()
                                        if data:
                                            with open(dest, "wb") as out_f:
                                                out_f.write(data)
                                            last_err = None
                                            break
                                except Exception as ae:
                                    last_err = ae
                                    if attempt < 2:
                                        time.sleep(0.6 * (attempt + 1))
                            if last_err is not None and (not os.path.isfile(dest) or os.path.getsize(dest) == 0):
                                raise last_err
                        if os.path.isfile(dest) and os.path.getsize(dest) > 0:
                            m_path = dest
                            pass
                    except Exception as de:
                        pass
            except Exception as e:
                pass

            self._append_chat_message(
                bot_id, chat_id, str(direction or "in"), fallback_text,
                msg_id=msg_id, reply_to=reply_to, reply_text=reply_text,
                ts=ts, media_type=m_type, media_path=m_path, media_meta=m_meta,
                entities=entities, grouped_id=grouped_id,
            )

        threading.Thread(target=_bg, daemon=True).start()

    def _record_custom_bot_chat_message(self, bot_id, msg, direction="in"):
        if not isinstance(msg, dict):
            return
        cfg = self._get_bot(bot_id)
        if not cfg or not bool(cfg.get("save_chats", False)):
            return
        chat = msg.get("chat") if isinstance(msg.get("chat"), dict) else {}
        chat_id = chat.get("id")
        if chat_id is None:
            return
        token = cfg.get("token") or ""
        msg_id = msg.get("message_id")
        rep_m = msg.get("reply_to_message") if isinstance(msg.get("reply_to_message"), dict) else None
        rep_id = rep_m.get("message_id") if rep_m else None
        rep_txt = self._extract_incoming_chat_text(rep_m) if rep_m else None
        txt = self._extract_incoming_chat_text(msg)
        ents = msg.get("entities") if isinstance(msg.get("entities"), list) else (msg.get("caption_entities") if isinstance(msg.get("caption_entities"), list) else None)
        has_media = any(msg.get(k) for k in ("photo", "sticker", "animation", "video_note", "video", "voice", "audio", "document", "location", "contact", "poll", "checklist"))
        if has_media:
            self._download_and_append_incoming_media(
                bot_id, token, chat_id, msg, txt,
                msg_id=msg_id, reply_to=rep_id, reply_text=rep_txt,
                ts=msg.get("date"), entities=ents, direction=direction,
            )
        elif txt:
            self._append_chat_message(
                bot_id, chat_id, str(direction or "in"), txt,
                msg_id=msg_id, reply_to=rep_id, reply_text=rep_txt,
                ts=msg.get("date"), entities=ents,
            )

    _CHAT_SIMPLE_ENTITIES = (
        "bold", "italic", "underline", "strikethrough", "spoiler",
        "code", "blockquote", "expandable_blockquote",
        "url", "mention", "hashtag", "cashtag", "bot_command",
    )

    def _clean_chat_entities(self, entities):
        clean_ents = []
        if not entities or not isinstance(entities, list):
            return clean_ents
        for ent in entities:
            if not isinstance(ent, dict):
                continue
            etype = str(ent.get("type") or "")
            offset = int(ent.get("offset") or 0)
            length = int(ent.get("length") or 0)
            if length <= 0 or offset < 0:
                continue
            if etype == "custom_emoji" and ent.get("custom_emoji_id"):
                clean_ents.append({
                    "type": "custom_emoji",
                    "offset": offset,
                    "length": length,
                    "custom_emoji_id": str(ent.get("custom_emoji_id")),
                })
            elif etype == "text_link" and ent.get("url"):
                clean_ents.append({
                    "type": "text_link",
                    "offset": offset,
                    "length": length,
                    "url": str(ent.get("url")),
                })
            elif etype == "pre":
                d = {"type": "pre", "offset": offset, "length": length}
                lang = ent.get("language")
                if lang:
                    d["language"] = str(lang)
                clean_ents.append(d)
            elif etype in self._CHAT_SIMPLE_ENTITIES:
                clean_ents.append({"type": etype, "offset": offset, "length": length})
        return clean_ents

    def _tl_entity_to_api_dict(self, ent):
        if ent is None:
            return None
        try:
            sname = str(ent.getClass().getSimpleName() or "")
            offset = int(getattr(ent, "offset", 0) or 0)
            length = int(getattr(ent, "length", 0) or 0)
            if length <= 0 or offset < 0:
                return None
            if "CustomEmoji" in sname:
                cid = int(getattr(ent, "document_id", 0) or 0)
                if cid:
                    return {"type": "custom_emoji", "offset": offset, "length": length, "custom_emoji_id": str(cid)}
                return None
            if "TextUrl" in sname:
                url = str(getattr(ent, "url", "") or "")
                if url:
                    return {"type": "text_link", "offset": offset, "length": length, "url": url}
                return None
            if "Blockquote" in sname:
                collapsed = bool(getattr(ent, "collapsed", False))
                return {"type": "expandable_blockquote" if collapsed else "blockquote", "offset": offset, "length": length}
            if "EntityPre" in sname:
                d = {"type": "pre", "offset": offset, "length": length}
                lang = str(getattr(ent, "language", "") or "")
                if lang:
                    d["language"] = lang
                return d
            if "EntityBold" in sname:
                return {"type": "bold", "offset": offset, "length": length}
            if "EntityItalic" in sname:
                return {"type": "italic", "offset": offset, "length": length}
            if "EntityUnderline" in sname:
                return {"type": "underline", "offset": offset, "length": length}
            if "EntityStrike" in sname:
                return {"type": "strikethrough", "offset": offset, "length": length}
            if "EntitySpoiler" in sname:
                return {"type": "spoiler", "offset": offset, "length": length}
            if "EntityCode" in sname:
                return {"type": "code", "offset": offset, "length": length}
            if "EntityUrl" in sname:
                return {"type": "url", "offset": offset, "length": length}
            if "EntityHashtag" in sname:
                return {"type": "hashtag", "offset": offset, "length": length}
            if "EntityCashtag" in sname:
                return {"type": "cashtag", "offset": offset, "length": length}
            if "EntityBotCommand" in sname:
                return {"type": "bot_command", "offset": offset, "length": length}
            if "EntityMention" in sname and "MentionName" not in sname:
                return {"type": "mention", "offset": offset, "length": length}
        except Exception:
            pass
        return None

    def _api_dict_to_tl_entity(self, ent):
        if not isinstance(ent, dict):
            return None
        try:
            etype = str(ent.get("type") or "")
            offset = int(ent.get("offset") or 0)
            length = int(ent.get("length") or 0)
            if length <= 0 or offset < 0:
                return None
            tl_ent = None
            if etype == "custom_emoji" and ent.get("custom_emoji_id"):
                tl_ent = TLRPC.TL_messageEntityCustomEmoji()
                tl_ent.document_id = jlong(int(ent.get("custom_emoji_id")))
            elif etype == "text_link" and ent.get("url"):
                tl_ent = TLRPC.TL_messageEntityTextUrl()
                tl_ent.url = str(ent.get("url"))
            elif etype == "pre":
                tl_ent = TLRPC.TL_messageEntityPre()
                tl_ent.language = str(ent.get("language") or "")
            elif etype in ("blockquote", "expandable_blockquote"):
                tl_ent = TLRPC.TL_messageEntityBlockquote()
                is_exp = (etype == "expandable_blockquote")
                try:
                    tl_ent.collapsed = is_exp
                    tl_ent.flags = jint(1 if is_exp else 0)
                except Exception:
                    pass
            elif etype == "bold":
                tl_ent = TLRPC.TL_messageEntityBold()
            elif etype == "italic":
                tl_ent = TLRPC.TL_messageEntityItalic()
            elif etype == "underline":
                tl_ent = TLRPC.TL_messageEntityUnderline()
            elif etype == "strikethrough":
                tl_ent = TLRPC.TL_messageEntityStrike()
            elif etype == "spoiler":
                tl_ent = TLRPC.TL_messageEntitySpoiler()
            elif etype == "code":
                tl_ent = TLRPC.TL_messageEntityCode()
            elif etype == "url":
                tl_ent = TLRPC.TL_messageEntityUrl()
            elif etype == "mention":
                tl_ent = TLRPC.TL_messageEntityMention()
            elif etype == "hashtag":
                tl_ent = TLRPC.TL_messageEntityHashtag()
            elif etype == "cashtag":
                tl_ent = TLRPC.TL_messageEntityCashtag()
            elif etype == "bot_command":
                tl_ent = TLRPC.TL_messageEntityBotCommand()
            if tl_ent is not None:
                tl_ent.offset = jint(offset)
                tl_ent.length = jint(length)
            return tl_ent
        except Exception:
            return None

    def _append_chat_message(self, bot_id, uid, direction, text, msg_id=None, reply_to=None, reply_text=None, ts=None, force=False, media_type=None, media_path=None, media_meta=None, entities=None, push_live=True, grouped_id=None):
        try:
            if not bot_id or not uid:
                return None
            if not force:
                b = self._get_bot(bot_id)
                if not b or not bool(b.get("save_chats", False)):
                    return None
            if isinstance(text, bool):
                text = ""
            clean_txt = str(text or "").strip()
            if not clean_txt and not media_type:
                return None
            entry = {
                "id": int(msg_id) if msg_id is not None else None,
                "dir": "out" if direction == "out" else "in",
                "text": clean_txt,
                "ts": int(ts if ts is not None else time.time()),
            }
            if reply_to is not None:
                entry["reply_to"] = int(reply_to)
            if reply_text:
                entry["reply_text"] = str(reply_text)[:180]
            if media_type:
                entry["media_type"] = str(media_type)
            if media_path:
                entry["media_path"] = str(media_path)
            if isinstance(media_meta, dict) and media_meta:
                entry["media_meta"] = media_meta
            if grouped_id:
                entry["grouped_id"] = int(grouped_id)
            if entities:
                clean_ents = self._clean_chat_entities(entities)
                if clean_ents:
                    entry["entities"] = clean_ents
            p = self._get_chat_history_path(bot_id, uid)
            with self._get_chat_io_lock():
                with open(p, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            pass
            if push_live:
                self._push_virtual_chat_message(bot_id, uid, entry)
            return entry
        except Exception:
            return None

    def _load_chat_messages(self, bot_id, uid, limit=400):
        try:
            p = self._get_chat_history_path(bot_id, uid)
            if not os.path.exists(p):
                pass
                return []
            items = []
            skipped_true = 0
            with self._get_chat_io_lock():
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            obj = json.loads(line)
                            if isinstance(obj, dict) and (obj.get("text") or obj.get("media_type")):
                                if not obj.get("media_type") and str(obj.get("text") or "").strip().lower() == "true":
                                    skipped_true += 1
                                    continue
                                items.append(obj)
                        except Exception:
                            pass
            if limit and len(items) > limit:
                items = items[-limit:]
            return items
        except Exception:
            return []

    def _delete_chat_messages(self, bot_id, uid, msg_ids):
        if not msg_ids:
            return 0
        target_ids = set()
        for mid in msg_ids:
            try:
                target_ids.add(int(mid))
            except Exception:
                pass
        if not target_ids:
            return 0
        try:
            p = self._get_chat_history_path(bot_id, uid)
            if not os.path.exists(p):
                return 0
            media_root = os.path.abspath(os.path.join(self._get_bot_dir(bot_id), "chats", "media"))
            kept_lines = []
            kept_media = set()
            removed_media = []
            removed_count = 0
            with self._get_chat_io_lock():
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        raw = line.strip()
                        if not raw:
                            continue
                        try:
                            obj = json.loads(raw)
                        except Exception:
                            kept_lines.append(raw)
                            continue
                        if not isinstance(obj, dict):
                            kept_lines.append(raw)
                            continue
                        try:
                            oid = int(obj.get("id"))
                        except Exception:
                            oid = None
                        mp = str(obj.get("media_path") or "")
                        if oid in target_ids:
                            removed_count += 1
                            if mp:
                                removed_media.append((mp, str(obj.get("media_type") or "")))
                        else:
                            kept_lines.append(raw)
                            if mp:
                                kept_media.add(os.path.abspath(mp))
                if removed_count > 0:
                    tmp_p = p + ".tmp"
                    with open(tmp_p, "w", encoding="utf-8") as f:
                        for ln in kept_lines:
                            f.write(ln + "\n")
                    os.replace(tmp_p, p)
            for mp, mtype in removed_media:
                try:
                    abs_mp = os.path.abspath(mp)
                    if abs_mp in kept_media:
                        continue
                    if abs_mp.startswith(media_root + os.sep) and os.path.isfile(abs_mp):
                        os.remove(abs_mp)
                    if mtype in ("video", "video_note") and abs_mp.startswith(media_root + os.sep):
                        thumb_dir = os.path.join(os.path.dirname(abs_mp), "thumbs")
                        did_val = abs(hash(mp)) & 0x7FFFFFFFFFFFFFFF
                        if did_val == 0:
                            did_val = 1
                        thumb_p = os.path.join(thumb_dir, f"{did_val}.jpg")
                        if os.path.isfile(thumb_p):
                            os.remove(thumb_p)
                except Exception:
                    pass
            return removed_count
        except Exception:
            return 0

    def _virtual_uid_for(self, bot_id, chat_id):
        key = f"{bot_id}:{chat_id}".encode("utf-8")
        return 900000000000 + (zlib.crc32(key) & 0xFFFFFFFF)

    def _purge_virtual_dialog(self, cur_acc, virtual_uid):
        try:
            MessagesControllerCls = find_class("org.telegram.messenger.MessagesController")
            NotificationCenterCls = find_class("org.telegram.messenger.NotificationCenter")
            if MessagesControllerCls is None:
                return
            mc = MessagesControllerCls.getInstance(jint(cur_acc))
            removed = False
            try:
                d_dict = get_private_field(mc, "dialogs_dict")
                if d_dict is not None and d_dict.get(jlong(virtual_uid)) is not None:
                    d_dict.remove(jlong(virtual_uid))
                    removed = True
            except Exception:
                pass
            try:
                all_d = get_private_field(mc, "allDialogs")
                if all_d is not None:
                    for i in range(int(all_d.size()) - 1, -1, -1):
                        d_obj = all_d.get(i)
                        if d_obj is not None and int(getattr(d_obj, "id", 0)) == int(virtual_uid):
                            all_d.remove(i)
                            removed = True
            except Exception:
                pass
            try:
                mc.removeDraftDialogIfNeed(jlong(virtual_uid))
            except Exception:
                pass
            if removed:
                pass
                if NotificationCenterCls is not None:
                    try:
                        NotificationCenterCls.getInstance(jint(cur_acc)).postNotificationName(NotificationCenterCls.dialogsNeedReload)
                    except Exception:
                        pass
        except Exception as e:
            pass

    def _build_tl_message_object(self, current_account, virtual_uid, my_uid, entry, fallback_id=1):
        TLRPC = find_class("org.telegram.tgnet.TLRPC")
        MessageObjectCls = find_class("org.telegram.messenger.MessageObject")
        if TLRPC is None or MessageObjectCls is None:
            return None
        is_out = (entry.get("dir") == "out")
        mid = entry.get("id")
        if mid is None:
            mid = int(fallback_id)
        else:
            mid = int(mid)
        m = TLRPC.TL_message()
        m.id = jint(mid)
        m.message = str(entry.get("text") or "")
        m.date = jint(int(entry.get("ts") or time.time()))
        m.out = bool(is_out)
        m.unread = False
        m.media_unread = False
        m.mentioned = False
        m.dialog_id = jlong(virtual_uid)
        peer = TLRPC.TL_peerUser()
        peer.user_id = jlong(virtual_uid)
        m.peer_id = peer
        from_peer = TLRPC.TL_peerUser()
        from_peer.user_id = jlong(my_uid if is_out else virtual_uid)
        m.from_id = from_peer
        flags = 256
        if is_out:
            flags |= 2
        rep_id = entry.get("reply_to")
        if rep_id is not None:
            try:
                rh = TLRPC.TL_messageReplyHeader()
                rh.flags = jint(16)
                rh.reply_to_msg_id = jint(int(rep_id))
                m.reply_to = rh
                flags |= 8
            except Exception:
                pass
        m.flags = jint(flags)
        mtype = str(entry.get("media_type") or "")
        mpath = str(entry.get("media_path") or "")
        mmeta = entry.get("media_meta") if isinstance(entry.get("media_meta"), dict) else {}
        if mtype:
            if not hasattr(self, "_vchat_media_paths"):
                self._vchat_media_paths = {}
            try:
                if mtype == "photo" and mpath and os.path.isfile(mpath):
                    media = TLRPC.TL_messageMediaPhoto()
                    photo = TLRPC.TL_photo()
                    pid_val = abs(hash(mpath)) & 0x7FFFFFFFFFFFFFFF
                    if pid_val == 0:
                        pid_val = 1
                    photo.id = jlong(pid_val)
                    photo.date = m.date
                    photo.dc_id = jint(1)
                    photo.file_reference = bytes()
                    pw = int(mmeta.get("w") or 0)
                    ph = int(mmeta.get("h") or 0)
                    if pw <= 0 or ph <= 0:
                        try:
                            BF = find_class("android.graphics.BitmapFactory")
                            BFO = find_class("android.graphics.BitmapFactory$Options")
                            if BF is not None and BFO is not None:
                                opts = BFO()
                                opts.inJustDecodeBounds = True
                                BF.decodeFile(mpath, opts)
                                if int(opts.outWidth) > 0 and int(opts.outHeight) > 0:
                                    pw = int(opts.outWidth)
                                    ph = int(opts.outHeight)
                        except Exception:
                            pass
                    ps = TLRPC.TL_photoSize()
                    ps.type = "x"
                    ps.w = jint(pw if pw > 0 else 800)
                    ps.h = jint(ph if ph > 0 else 800)
                    ps.size = jint(int(os.path.getsize(mpath)))
                    try:
                        loc = TLRPC.TL_fileLocationToBeDeprecated()
                        loc.dc_id = jint(1)
                        loc.volume_id = jlong(pid_val)
                        loc.local_id = jint(1)
                        ps.location = loc
                    except Exception:
                        pass
                    photo.sizes.add(ps)
                    media.photo = photo
                    media.flags = jint(1)
                    m.media = media
                    m.attachPath = mpath
                    flags |= 512
                    m.flags = jint(flags)
                    self._vchat_media_paths[int(pid_val)] = mpath
                    cap = str(mmeta.get("caption") or "")
                    _photo_tag = f"[{self._t('chat_media_photo')}]"
                    if m.message in (_photo_tag, "[Фото]", "") or m.message.startswith(_photo_tag + "\n") or m.message.startswith("[Фото]\n"):
                        m.message = cap
                elif (mtype in ("video", "video_note", "document", "sticker", "voice", "audio", "gif") and mpath and os.path.isfile(mpath)) or (mtype in ("document", "audio", "voice", "video", "video_note") and (mmeta.get("filename") or mmeta.get("title") or m.message)):
                    has_local_f = bool(mpath and os.path.isfile(mpath))
                    media = TLRPC.TL_messageMediaDocument()
                    doc = TLRPC.TL_document()
                    did_key_src = mpath if has_local_f else f"{mtype}:{mid}:{mmeta.get('filename') or mmeta.get('title') or m.message}"
                    did_val = abs(hash(did_key_src)) & 0x7FFFFFFFFFFFFFFF
                    if did_val == 0:
                        did_val = 1
                    doc.id = jlong(did_val)
                    doc.date = m.date
                    doc.dc_id = jint(1)
                    doc.size = jlong(int(os.path.getsize(mpath)) if has_local_f else int(mmeta.get("size") or 0))
                    doc.file_reference = bytes()
                    if has_local_f:
                        try:
                            doc.localPath = mpath
                        except Exception:
                            pass
                    default_mime = {
                        "video": "video/mp4",
                        "video_note": "video/mp4",
                        "sticker": "image/webp",
                        "voice": "audio/ogg",
                        "audio": "audio/mpeg",
                        "gif": "video/mp4",
                        "document": "application/octet-stream",
                    }.get(mtype, "application/octet-stream")
                    low_mp = mpath.lower()
                    if mtype == "sticker":
                        if low_mp.endswith(".webm"):
                            doc.mime_type = "video/webm"
                        elif low_mp.endswith(".tgs"):
                            doc.mime_type = "application/x-tgsticker"
                        else:
                            doc.mime_type = str(mmeta.get("mime") or "image/webp")
                    else:
                        doc.mime_type = str(mmeta.get("mime") or default_mime)
                    fname = str(mmeta.get("filename") or (os.path.basename(mpath) if mpath else ""))
                    if not fname and mtype == "audio" and not mmeta.get("title"):
                        fname = self._t('chat_media_audio')
                    if fname:
                        afn = TLRPC.TL_documentAttributeFilename()
                        afn.file_name = fname
                        doc.attributes.add(afn)
                    if mtype == "sticker":
                        ast = TLRPC.TL_documentAttributeSticker()
                        ast.alt = str(mmeta.get("emoji") or "")
                        ast.stickerset = TLRPC.TL_inputStickerSetEmpty()
                        doc.attributes.add(ast)
                        try:
                            ais = TLRPC.TL_documentAttributeImageSize()
                            ais.w = jint(512)
                            ais.h = jint(512)
                            doc.attributes.add(ais)
                        except Exception:
                            pass
                        if low_mp.endswith(".tgs"):
                            try:
                                ts_p = TLRPC.TL_photoSize()
                                ts_p.type = "s"
                                ts_p.w = jint(128)
                                ts_p.h = jint(128)
                                ts_p.size = jint(1)
                                tloc = TLRPC.TL_fileLocationToBeDeprecated()
                                tloc.dc_id = jint(1)
                                tloc.volume_id = jlong(0)
                                tloc.local_id = jint(1)
                                ts_p.location = tloc
                                doc.thumbs.add(ts_p)
                            except Exception:
                                pass
                        m.message = ""
                    elif mtype == "gif":
                        doc.attributes.add(TLRPC.TL_documentAttributeAnimated())
                        try:
                            avd = TLRPC.TL_documentAttributeVideo()
                            avd.duration = float(mmeta.get("duration") or 1)
                            avd.w = jint(int(mmeta.get("w") or 480))
                            avd.h = jint(int(mmeta.get("h") or 480))
                            doc.attributes.add(avd)
                        except Exception:
                            pass
                    elif mtype == "voice":
                        av = TLRPC.TL_documentAttributeAudio()
                        av.voice = True
                        av.duration = jint(int(mmeta.get("duration") or 0))
                        doc.attributes.add(av)
                    elif mtype == "audio":
                        aa = TLRPC.TL_documentAttributeAudio()
                        aa.voice = False
                        aa.duration = jint(int(mmeta.get("duration") or 0))
                        if mmeta.get("title"):
                            aa.title = str(mmeta.get("title"))
                            aa.flags = jint(aa.flags | 1)
                        if mmeta.get("performer"):
                            aa.performer = str(mmeta.get("performer"))
                            aa.flags = jint(aa.flags | 2)
                        doc.attributes.add(aa)
                    elif mtype == "video":
                        avd = TLRPC.TL_documentAttributeVideo()
                        avd.supports_streaming = True
                        avd.duration = float(mmeta.get("duration") or 0)
                        avd.w = jint(int(mmeta.get("w") or 640))
                        avd.h = jint(int(mmeta.get("h") or 640))
                        doc.attributes.add(avd)
                    elif mtype == "video_note":
                        avd = TLRPC.TL_documentAttributeVideo()
                        avd.round_message = True
                        avd.supports_streaming = True
                        avd.duration = float(mmeta.get("duration") or 0)
                        avd.w = jint(int(mmeta.get("w") or 384))
                        avd.h = jint(int(mmeta.get("h") or 384))
                        doc.attributes.add(avd)
                    if mtype in ("video", "video_note") and has_local_f:
                        try:
                            thumb_dir = os.path.join(os.path.dirname(mpath), "thumbs")
                            thumb_p = os.path.join(thumb_dir, f"{did_val}.jpg")
                            if os.path.isfile(thumb_p) and os.path.getsize(thumb_p) > 0:
                                t_id = abs(hash(f"vthumb:{thumb_p}")) & 0x7FFFFFFFFFFFFFFF or 2
                                ps_t = TLRPC.TL_photoSize()
                                ps_t.type = "m"
                                ps_t.w = jint(int(mmeta.get("w") or 320))
                                ps_t.h = jint(int(mmeta.get("h") or 320))
                                ps_t.size = jint(int(os.path.getsize(thumb_p)))
                                tl_t = TLRPC.TL_fileLocationToBeDeprecated()
                                tl_t.dc_id = jint(1)
                                tl_t.volume_id = jlong(t_id)
                                tl_t.local_id = jint(1)
                                ps_t.location = tl_t
                                doc.thumbs.add(ps_t)
                                self._vchat_media_paths[int(t_id)] = thumb_p
                            else:
                                def _gen_vthumb(_mp=mpath, _td=thumb_dir, _tp=thumb_p):
                                    try:
                                        os.makedirs(_td, exist_ok=True)
                                        TU = find_class("android.media.ThumbnailUtils")
                                        BC = find_class("android.graphics.Bitmap$CompressFormat")
                                        FOS = find_class("java.io.FileOutputStream")
                                        if TU is not None and BC is not None and FOS is not None:
                                            bmp = TU.createVideoThumbnail(_mp, jint(1))
                                            if bmp is not None:
                                                tmp_t = _tp + ".tmp"
                                                fos = FOS(tmp_t)
                                                bmp.compress(BC.JPEG, jint(80), fos)
                                                fos.flush()
                                                fos.close()
                                                os.replace(tmp_t, _tp)
                                    except Exception:
                                        pass
                                threading.Thread(target=_gen_vthumb, daemon=True).start()
                        except Exception:
                            pass
                    media.document = doc
                    media.flags = jint(1)
                    m.media = media
                    if has_local_f:
                        m.attachPath = mpath
                        self._vchat_media_paths[int(did_val)] = mpath
                    flags |= 512
                    m.flags = jint(flags)
                    cap = str(mmeta.get("caption") or "")
                    if (cap and m.message.startswith("[") and "]\n" in m.message) or (m.message.startswith("[") and m.message.endswith("]")):
                        m.message = cap
                elif mtype == "geo" and mmeta.get("lat") is not None and mmeta.get("lon") is not None:
                    media = TLRPC.TL_messageMediaGeo()
                    gp = TLRPC.TL_geoPoint()
                    gp.lat = float(mmeta.get("lat"))
                    gp._long = float(mmeta.get("lon"))
                    media.geo = gp
                    m.media = media
                    m.message = ""
                    flags |= 512
                    m.flags = jint(flags)
                elif mtype == "contact" and mmeta.get("phone"):
                    media = TLRPC.TL_messageMediaContact()
                    media.phone_number = str(mmeta.get("phone") or "")
                    media.first_name = str(mmeta.get("first_name") or "")
                    media.last_name = str(mmeta.get("last_name") or "")
                    media.vcard = ""
                    media.user_id = jlong(0)
                    m.media = media
                    m.message = ""
                    flags |= 512
                    m.flags = jint(flags)
                elif mtype == "poll" and mmeta.get("question"):
                    media = TLRPC.TL_messageMediaPoll()
                    pl = TLRPC.TL_poll()
                    pl.id = jlong(abs(hash(f"poll:{mid}:{mmeta.get('question')}")) & 0x7FFFFFFFFFFFFFFF or 1)
                    pl.closed = bool(mmeta.get("closed", False))
                    pl.public_voters = bool(mmeta.get("public_voters", False))
                    pl.multiple_choice = bool(mmeta.get("multiple", False))
                    pl.quiz = bool(mmeta.get("quiz", False))
                    q_tw = TLRPC.TL_textWithEntities()
                    q_tw.text = str(mmeta.get("question") or self._t('chat_media_poll'))
                    pl.question = q_tw
                    res_p = TLRPC.TL_pollResults()
                    res_p.total_voters = jint(int(mmeta.get("total_voters") or 0))
                    res_p.flags = jint(4)
                    for idx_o, opt in enumerate(mmeta.get("options") or []):
                        opt_txt = str(opt.get("text") if isinstance(opt, dict) else opt or "").strip()
                        opt_v = int(opt.get("voters") or 0) if isinstance(opt, dict) else 0
                        if not opt_txt:
                            continue
                        ans = TLRPC.TL_pollAnswer()
                        t_tw = TLRPC.TL_textWithEntities()
                        t_tw.text = opt_txt
                        ans.text = t_tw
                        ans.option = bytes([idx_o + 1])
                        pl.answers.add(ans)
                        if opt_v > 0:
                            vac = TLRPC.TL_pollAnswerVoters()
                            vac.option = bytes([idx_o + 1])
                            vac.voters = jint(opt_v)
                            res_p.results.add(vac)
                            res_p.flags = jint(int(res_p.flags) | 2)
                    media.poll = pl
                    media.results = res_p
                    m.media = media
                    m.message = ""
                    flags |= 512
                    m.flags = jint(flags)
                elif mtype == "todo" and (mmeta.get("items") or mmeta.get("title")):
                    media = TLRPC.TL_messageMediaToDo()
                    tl = TLRPC.TodoList()
                    tl.others_can_append = bool(mmeta.get("others_can_append", False))
                    tl.others_can_complete = bool(mmeta.get("others_can_complete", False))
                    title_tw = TLRPC.TL_textWithEntities()
                    title_tw.text = str(mmeta.get("title") or self._t('chat_media_checklist'))
                    tl.title = title_tw
                    for idx_t, it in enumerate(mmeta.get("items") or [], start=1):
                        it_txt = str(it.get("text") if isinstance(it, dict) else it or "").strip()
                        it_id = int(it.get("id") or idx_t) if isinstance(it, dict) else idx_t
                        it_done = bool(it.get("done", False)) if isinstance(it, dict) else False
                        ti = TLRPC.TodoItem()
                        ti.id = jint(it_id)
                        ti_tw = TLRPC.TL_textWithEntities()
                        ti_tw.text = it_txt
                        ti.title = ti_tw
                        tl.list.add(ti)
                        if it_done:
                            tc = TLRPC.TL_todoCompletion()
                            tc.id = jint(it_id)
                            tc.date = m.date
                            p_by = TLRPC.TL_peerUser()
                            p_by.user_id = jlong(my_uid if is_out else virtual_uid)
                            tc.completed_by = p_by
                            media.completions.add(tc)
                            media.flags = jint(1)
                    media.todo = tl
                    m.media = media
                    m.message = ""
                    flags |= 512
                    m.flags = jint(flags)
            except Exception as me:
                pass
        if entry.get("grouped_id"):
            try:
                m.grouped_id = jlong(int(entry["grouped_id"]))
                flags |= 131072
                m.flags = jint(flags)
            except Exception:
                pass
        raw_ents = entry.get("entities")
        if raw_ents and isinstance(raw_ents, list):
            try:
                added_ent = False
                for ent in raw_ents:
                    tl_ent = self._api_dict_to_tl_entity(ent)
                    if tl_ent is not None:
                        m.entities.add(tl_ent)
                        added_ent = True
                if added_ent:
                    flags |= 128
                    m.flags = jint(flags)
            except Exception:
                pass
        raw_reacts = entry.get("reactions")
        if raw_reacts and isinstance(raw_reacts, list):
            try:
                self._apply_tl_reactions(m, raw_reacts)
            except Exception as re_e:
                pass
        mo = MessageObjectCls(jint(current_account), m, True, False)
        if mtype and mpath and os.path.isfile(mpath):
            try:
                mo.mediaExists = True
                mo.attachPathExists = True
            except Exception:
                pass
        return mo

    def _ensure_virtual_chat_hooks(self):
        if getattr(self, "_vchat_hooks_installed", False):
            return True
        try:
            MessagesControllerCls = find_class("org.telegram.messenger.MessagesController")
            SendMessagesHelperCls = find_class("org.telegram.messenger.SendMessagesHelper")
            SendMessageParamsCls = find_class("org.telegram.messenger.SendMessagesHelper$SendMessageParams")
            MediaDataControllerCls = find_class("org.telegram.messenger.MediaDataController")
            NotificationCenterCls = find_class("org.telegram.messenger.NotificationCenter")
            UserConfigCls = find_class("org.telegram.messenger.UserConfig")
            ArrayListCls = find_class("java.util.ArrayList")
            if not all([MessagesControllerCls, SendMessagesHelperCls, SendMessageParamsCls, NotificationCenterCls, UserConfigCls, ArrayListCls]):
                pass
                return False
            if not hasattr(self, "_virtual_bot_chats"):
                self._virtual_bot_chats = {}
            if not hasattr(self, "_vchat_hook_refs"):
                self._vchat_hook_refs = []
            JavaClass = find_class("java.lang.Class")

            def _reflect_cls(fqn, py_cls=None):
                try:
                    if JavaClass is not None:
                        return JavaClass.forName(fqn)
                except Exception:
                    pass
                return getattr(py_cls, "class_", None) if py_cls is not None else None

            mc_jcls = _reflect_cls("org.telegram.messenger.MessagesController", MessagesControllerCls)
            sh_jcls = _reflect_cls("org.telegram.messenger.SendMessagesHelper", SendMessagesHelperCls)
            sp_jcls = _reflect_cls("org.telegram.messenger.SendMessagesHelper$SendMessageParams", SendMessageParamsCls)
            mdc_jcls = _reflect_cls("org.telegram.messenger.MediaDataController", MediaDataControllerCls)
            plugin_ref = self

            def _get_vchat(dialog_id):
                try:
                    return plugin_ref._virtual_bot_chats.get(int(dialog_id))
                except Exception:
                    return None

            load_m = None
            try:
                if mc_jcls is not None:
                    for m in mc_jcls.getDeclaredMethods():
                        if str(m.getName()) == "loadMessagesInternal" and len(m.getParameterTypes()) >= 20:
                            load_m = m
                            break
            except Exception as e:
                pass
            if load_m is not None:
                load_m.setAccessible(True)
                pass

                class _VChatLoadHook(MethodHook):
                    def before_hooked_method(self, param):
                        try:
                            args = param.args
                            dialog_id = int(args[0])
                            info = _get_vchat(dialog_id)
                            if not info:
                                return
                            param.setResult(None)
                            req_count = int(args[3])
                            max_id = int(args[4])
                            class_guid = int(args[8])
                            load_type = int(args[9])
                            mode = int(args[11])
                            load_index = int(args[13])
                            cur_acc = int(UserConfigCls.selectedAccount)
                            pass
                            plugin_ref._purge_virtual_dialog(cur_acc, dialog_id)
                            if max_id > 0 or mode != 0:
                                empty_list = ArrayListCls()
                                def _post_empty():
                                    try:
                                        nc = NotificationCenterCls.getInstance(jint(cur_acc))
                                        anim_ip = False
                                        try:
                                            anim_ip = bool(nc.isAnimationInProgress())
                                        except Exception:
                                            pass
                                        nc.postNotificationNameInternal(
                                            NotificationCenterCls.messagesDidLoad,
                                            True,
                                            jlong(dialog_id), jint(0), empty_list, False, jint(0), jint(0), jint(0), jint(0),
                                            jint(load_type), True, jint(class_guid), jint(load_index), jint(max_id), jint(0), jint(mode)
                                        )
                                        pass
                                    except Exception as pe:
                                        pass
                                run_on_ui_thread(_post_empty, 40)
                                return

                            my_uid = int(UserConfigCls.getInstance(jint(cur_acc)).getClientUserId())
                            raw_msgs = plugin_ref._load_chat_messages(info["bot_id"], info["chat_id"])
                            by_id = {}
                            built = []
                            next_fb = 1
                            for entry in raw_msgs:
                                eid = entry.get("id")
                                if eid is not None:
                                    try:
                                        eid_i = int(eid)
                                        if eid_i >= next_fb:
                                            next_fb = eid_i + 1
                                    except Exception:
                                        pass
                            prev_id = 0
                            for idx, entry in enumerate(raw_msgs):
                                if entry.get("id") is None:
                                    fb_id = next_fb
                                    next_fb += 1
                                else:
                                    fb_id = int(entry.get("id"))
                                mo = plugin_ref._build_tl_message_object(cur_acc, dialog_id, my_uid, entry, fallback_id=fb_id)
                                if mo is not None:
                                    mid_i = int(mo.getId())
                                    if mid_i in by_id:
                                        mid_i = next_fb
                                        next_fb += 1
                                        try:
                                            mo.messageOwner.id = jint(mid_i)
                                        except Exception:
                                            pass
                                    by_id[mid_i] = mo
                                    built.append((mid_i, mo, entry))
                            built.sort(key=lambda x: x[0])
                            for mid_i, mo, entry in built:
                                rep_id = entry.get("reply_to")
                                if rep_id is not None and int(rep_id) in by_id:
                                    try:
                                        mo.replyMessageObject = by_id[int(rep_id)]
                                    except Exception:
                                        pass
                            java_objs = ArrayListCls()
                            for _, mo, _ in reversed(built):
                                java_objs.add(mo)
                            last_mid = int(built[-1][0]) if built else 0
                            last_date = int(built[-1][2].get("ts") or 0) if built else 0
                            cnt_val = len(built)

                            def _post():
                                try:
                                    nc = NotificationCenterCls.getInstance(jint(cur_acc))
                                    anim_ip = False
                                    pp_cnt = -1
                                    obs_cnt = -1
                                    try:
                                        anim_ip = bool(nc.isAnimationInProgress())
                                    except Exception:
                                        pass
                                    try:
                                        pp = get_private_field(nc, "postponeCallbackList")
                                        pp_cnt = int(pp.size()) if pp is not None else -1
                                    except Exception:
                                        pass
                                    try:
                                        obs_map = get_private_field(nc, "observers")
                                        obs_list = obs_map.get(jint(NotificationCenterCls.messagesDidLoad)) if obs_map is not None else None
                                        obs_cnt = int(obs_list.size()) if obs_list is not None else -1
                                    except Exception:
                                        pass
                                    cur_f_before = get_last_fragment()
                                    cg_before = None
                                    if cur_f_before is not None and "ChatActivity" in str(cur_f_before.getClass().getSimpleName()):
                                        try:
                                            cg_before = get_private_field(cur_f_before, "classGuid")
                                        except Exception:
                                            pass
                                    msg_args = (
                                        jlong(dialog_id), jint(cnt_val), java_objs, False,
                                        jint(0), jint(last_mid), jint(0), jint(last_date),
                                        jint(load_type), True, jint(class_guid), jint(load_index),
                                        jint(max_id), jint(0), jint(mode)
                                    )
                                    nc.postNotificationNameInternal(
                                        NotificationCenterCls.messagesDidLoad,
                                        True,
                                        *msg_args
                                    )
                                    pass
                                    try:
                                        cur_f = get_last_fragment()
                                        if cur_f is not None and "ChatActivity" in str(cur_f.getClass().getSimpleName()):
                                            fl_v = get_private_field(cur_f, "firstLoading")
                                            wfl_v = get_private_field(cur_f, "waitingForLoad")
                                            msgs_v = get_private_field(cur_f, "messages")
                                            wfl_s = str(wfl_v) if wfl_v is not None else "None"
                                            msgs_n = int(msgs_v.size()) if msgs_v is not None else -1
                                            pass
                                            if wfl_v is not None and int(msgs_n) == 0 and cnt_val > 0 and bool(wfl_v.contains(jint(load_index))):
                                                pass
                                                cur_f.didReceivedNotification(
                                                    jint(NotificationCenterCls.messagesDidLoad),
                                                    jint(cur_acc),
                                                    *msg_args
                                                )
                                                fl_v2 = get_private_field(cur_f, "firstLoading")
                                                wfl_v2 = get_private_field(cur_f, "waitingForLoad")
                                                msgs_v2 = get_private_field(cur_f, "messages")
                                                pass
                                    except Exception:
                                        pass
                                except Exception:
                                    pass

                            run_on_ui_thread(_post, 60)
                        except Exception:
                            pass

                self._vchat_hook_refs.append(self.hook_method(load_m, _VChatLoadHook()))
            else:
                pass

            send_m = None
            try:
                if sh_jcls is not None and sp_jcls is not None:
                    send_m = sh_jcls.getDeclaredMethod("sendMessage", sp_jcls)
            except Exception as e:
                pass
            if send_m is not None:
                send_m.setAccessible(True)
                pass

                class _VChatSendHook(MethodHook):
                    def before_hooked_method(self, param):
                        try:
                            sp = param.args[0]
                            if sp is None:
                                return
                            peer_id = int(sp.peer)
                            info = _get_vchat(peer_id)
                            if not info:
                                return
                            param.setResult(None)
                            txt = str(sp.message or sp.caption or "").strip()
                            f_path = str(sp.path or "").strip()
                            if f_path.startswith("file://"):
                                f_path = f_path[7:]
                            has_photo = (sp.photo is not None)
                            has_doc = (sp.document is not None)
                            has_loc = (sp.location is not None)
                            has_contact = (sp.user is not None)
                            has_poll = (sp.poll is not None)
                            has_todo = (sp.todo is not None)
                            rich_obj = getattr(sp, "richMessage", None)
                            if not txt and rich_obj is not None:
                                def _extract_rt(obj, depth=0):
                                    if obj is None or depth > 6:
                                        return ""
                                    if isinstance(obj, str):
                                        return obj
                                    if hasattr(obj, "text") and not hasattr(obj, "blocks"):
                                        tv = getattr(obj, "text", None)
                                        if isinstance(tv, str):
                                            return tv
                                        s = _extract_rt(tv, depth + 1)
                                        if s:
                                            return s
                                    if hasattr(obj, "texts"):
                                        ts = getattr(obj, "texts", None)
                                        if ts is not None:
                                            parts = []
                                            try:
                                                for ii in range(int(ts.size())):
                                                    p = _extract_rt(ts.get(ii), depth + 1)
                                                    if p:
                                                        parts.append(p)
                                            except Exception:
                                                pass
                                            if parts:
                                                return "".join(parts)
                                    for attr in ("blocks", "items", "rows"):
                                        lst = getattr(obj, attr, None)
                                        if lst is not None and hasattr(lst, "size"):
                                            lines = []
                                            try:
                                                for ii in range(int(lst.size())):
                                                    p = _extract_rt(lst.get(ii), depth + 1)
                                                    if p:
                                                        lines.append(p)
                                            except Exception:
                                                pass
                                            if lines:
                                                return "\n".join(lines)
                                    for attr in ("title", "subtitle", "header", "caption"):
                                        sub = getattr(obj, attr, None)
                                        if sub is not None:
                                            s = _extract_rt(sub, depth + 1)
                                            if s:
                                                return s
                                    return ""
                                try:
                                    rtxt = _extract_rt(rich_obj).strip()
                                    if rtxt:
                                        txt = rtxt
                                        pass
                                except Exception as rme:
                                    pass
                            doc_mime = ""
                            doc_fname = ""
                            doc_duration = 0
                            doc_title = ""
                            doc_performer = ""
                            doc_w = 0
                            doc_h = 0
                            is_sticker = False
                            is_animated = False
                            is_voice = False
                            is_audio = False
                            is_video_note = False
                            if has_doc:
                                try:
                                    doc_mime = str(sp.document.mime_type or "")
                                    attrs = sp.document.attributes
                                    if attrs is not None:
                                        for i in range(int(attrs.size())):
                                            a = attrs.get(i)
                                            if a is None:
                                                continue
                                            sname = str(a.getClass().getSimpleName())
                                            if "Sticker" in sname:
                                                is_sticker = True
                                            elif "Animated" in sname:
                                                is_animated = True
                                            elif "Filename" in sname:
                                                doc_fname = str(getattr(a, "file_name", "") or "")
                                            elif "Audio" in sname:
                                                doc_duration = int(getattr(a, "duration", 0) or 0)
                                                if bool(getattr(a, "voice", False)):
                                                    is_voice = True
                                                else:
                                                    is_audio = True
                                                    doc_title = str(getattr(a, "title", "") or "")
                                                    doc_performer = str(getattr(a, "performer", "") or "")
                                            elif "Video" in sname:
                                                doc_duration = int(getattr(a, "duration", 0) or 0)
                                                doc_w = int(getattr(a, "w", 0) or 0)
                                                doc_h = int(getattr(a, "h", 0) or 0)
                                                if bool(getattr(a, "round_message", False)):
                                                    is_video_note = True
                                except Exception:
                                    pass
                            if not f_path and (has_doc or has_photo):
                                try:
                                    FileLoaderCls = find_class("org.telegram.messenger.FileLoader")
                                    cur_acc_f = int(UserConfigCls.selectedAccount)
                                    if FileLoaderCls is not None:
                                        fl = FileLoaderCls.getInstance(jint(cur_acc_f))
                                        attach = sp.document if has_doc else None
                                        if not has_doc and has_photo:
                                            try:
                                                sizes = sp.photo.sizes
                                                if sizes is not None:
                                                    attach = FileLoaderCls.getClosestPhotoSizeWithSize(sizes, jint(1280))
                                            except Exception:
                                                attach = None
                                        if attach is not None:
                                            for use_cache in (True, False):
                                                jf = fl.getPathToAttach(attach, use_cache)
                                                if jf is not None:
                                                    cand = str(jf.getAbsolutePath() or "")
                                                    if cand and os.path.isfile(cand):
                                                        f_path = cand
                                                        break
                                                    if not f_path and cand and not os.path.isdir(cand):
                                                        f_path = cand
                                except Exception as fle:
                                    pass
                            f_exists = bool(f_path and os.path.isfile(f_path))
                            pass
                            if not any([txt, f_exists, has_loc, has_contact, has_poll, has_todo, has_doc, has_photo]):
                                return
                            if not any([txt, f_exists, has_loc, has_contact, has_poll, has_todo]) and not f_path:
                                pass
                                run_on_ui_thread(lambda: BulletinHelper.show_error(plugin_ref._t('chat_send_error')))
                                return
                            rep_mo = sp.replyToMsg
                            rep_id = None
                            rep_txt = None
                            if rep_mo is not None:
                                try:
                                    rid = int(rep_mo.getId())
                                    real_rid = plugin_ref._resolve_real_msg_id(peer_id, rid) if hasattr(plugin_ref, "_resolve_real_msg_id") else rid
                                    if 0 < real_rid < 900000:
                                        rep_id = real_rid
                                    rep_txt = str(rep_mo.messageText or "")[:180]
                                except Exception:
                                    pass
                            out_entities = []
                            try:
                                raw_sp_ents = sp.entities
                                if raw_sp_ents is not None:
                                    for i in range(int(raw_sp_ents.size())):
                                        ent_d = plugin_ref._tl_entity_to_api_dict(raw_sp_ents.get(i))
                                        if ent_d is not None:
                                            out_entities.append(ent_d)
                            except Exception:
                                pass
                            token = info.get("token") or ""
                            if not token:
                                run_on_ui_thread(lambda: BulletinHelper.show_error(plugin_ref._t('chat_no_token')))
                                return

                            def _is_album_candidate():
                                if any([has_loc, has_contact, has_poll, has_todo, is_sticker, is_voice, is_video_note, is_animated]):
                                    return False
                                if not (has_photo or has_doc):
                                    return False
                                return True

                            def _detect_album_type(lp):
                                low_lp = (lp or "").lower()
                                if has_photo or low_lp.endswith((".jpg", ".jpeg", ".png")):
                                    return "photo"
                                if low_lp.endswith((".mp4", ".mov")) or doc_mime.startswith("video/"):
                                    return "video"
                                if is_audio or low_lp.endswith((".mp3", ".m4a", ".flac", ".wav")) or doc_mime.startswith("audio/"):
                                    return "audio"
                                return "document"

                            def _send_media_group_chunk(chunk):
                                media_items = []
                                file_paths = []
                                cap_idx = -1
                                for idx_i, it in enumerate(chunk):
                                    if it["txt"]:
                                        cap_idx = idx_i
                                        break
                                for idx_i, it in enumerate(chunk):
                                    file_paths.append(it["path"])
                                    m_obj = {"type": it["mg_type"], "media": f"attach://file{idx_i}"}
                                    if idx_i == cap_idx and it["txt"]:
                                        m_obj["caption"] = it["txt"]
                                        if it["entities"]:
                                            m_obj["caption_entities"] = it["entities"]
                                    if it["mg_type"] == "video":
                                        if it["doc_duration"]:
                                            m_obj["duration"] = int(it["doc_duration"])
                                        if it["doc_w"]:
                                            m_obj["width"] = int(it["doc_w"])
                                        if it["doc_h"]:
                                            m_obj["height"] = int(it["doc_h"])
                                    elif it["mg_type"] == "audio":
                                        if it["doc_duration"]:
                                            m_obj["duration"] = int(it["doc_duration"])
                                        if it["doc_title"]:
                                            m_obj["title"] = str(it["doc_title"])
                                        if it["doc_performer"]:
                                            m_obj["performer"] = str(it["doc_performer"])
                                    media_items.append(m_obj)
                                max_sz = max((int(os.path.getsize(it["path"])) for it in chunk), default=0)
                                _to = 120 if max_sz > 5 * 1024 * 1024 else 60
                                return plugin_ref._tg_api_media_group(
                                    token, info["chat_id"], chunk[0]["mg_type"], file_paths,
                                    timeout=_to, media_items=media_items, reply_to=chunk[0].get("rep_id"),
                                )

                            def _flush_album(batch_key):
                                lock_a = getattr(plugin_ref, "_vchat_album_lock", None)
                                if lock_a is None:
                                    return
                                with lock_a:
                                    buf_map = getattr(plugin_ref, "_vchat_album_buffers", None)
                                    if not isinstance(buf_map, dict):
                                        return
                                    items_b = buf_map.pop(batch_key, None)
                                if not items_b:
                                    return
                                if len(items_b) == 1:
                                    threading.Thread(target=items_b[0]["send_single"], daemon=True).start()
                                    return
                                def _send_batch_bg():
                                    try:
                                        valid = []
                                        for it in items_b:
                                            lp = it["path"]
                                            if not lp or not os.path.isfile(lp):
                                                continue
                                            fsz = int(os.path.getsize(lp))
                                            if fsz > 50 * 1024 * 1024:
                                                _mb = round(fsz / (1024 * 1024), 1)
                                                run_on_ui_thread(lambda mb=_mb: BulletinHelper.show_error(plugin_ref._t('chat_file_too_large', mb=mb)))
                                                continue
                                            it["size"] = fsz
                                            it["mg_type"] = it["detect_type"](lp)
                                            valid.append(it)
                                        if len(valid) == 0:
                                            return
                                        if len(valid) == 1:
                                            valid[0]["send_single"]()
                                            return
                                        sub_groups = []
                                        for it in valid:
                                            grp_k = "pv" if it["mg_type"] in ("photo", "video") else it["mg_type"]
                                            if not sub_groups or sub_groups[-1][0] != grp_k:
                                                sub_groups.append((grp_k, []))
                                            sub_groups[-1][1].append(it)
                                        for _, grp_items in sub_groups:
                                            for st in range(0, len(grp_items), 10):
                                                chunk = grp_items[st:st + 10]
                                                if len(chunk) == 1:
                                                    chunk[0]["send_single"]()
                                                    continue
                                                res_list = _send_media_group_chunk(chunk)
                                                if not isinstance(res_list, list):
                                                    continue
                                                fallback_gid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
                                                for idx_r, it in enumerate(chunk):
                                                    res_m = res_list[idx_r] if idx_r < len(res_list) and isinstance(res_list[idx_r], dict) else {}
                                                    sent_id = res_m.get("message_id")
                                                    mg_raw = res_m.get("media_group_id")
                                                    try:
                                                        grouped_id = int(mg_raw) & 0x7FFFFFFFFFFFFFFF if mg_raw else fallback_gid
                                                    except Exception:
                                                        grouped_id = fallback_gid
                                                    mt = it["mg_type"]
                                                    if mt == "photo":
                                                        _lbl = plugin_ref._t('chat_media_photo')
                                                        disp_t = f"[{_lbl}]\n{it['txt']}" if it["txt"] else f"[{_lbl}]"
                                                    elif mt == "video":
                                                        _lbl = plugin_ref._t('chat_media_video')
                                                        disp_t = f"[{_lbl}]\n{it['txt']}" if it["txt"] else f"[{_lbl}]"
                                                    elif mt == "audio":
                                                        _lbl = plugin_ref._t('chat_media_audio')
                                                        disp_t = f"[{_lbl}: {os.path.basename(it['path'])}]\n{it['txt']}" if it["txt"] else f"[{_lbl}: {os.path.basename(it['path'])}]"
                                                    else:
                                                        _lbl = plugin_ref._t('chat_media_document')
                                                        fn_d = it["doc_fname"] or os.path.basename(it["path"])
                                                        disp_t = f"[{_lbl}: {fn_d}]\n{it['txt']}" if it["txt"] else f"[{_lbl}: {fn_d}]"
                                                    m_meta_i = {"mime": it["doc_mime"], "caption": it["txt"], "filename": it["doc_fname"] or os.path.basename(it["path"]), "size": it["size"]}
                                                    if mt == "video":
                                                        m_meta_i.update({"duration": it["doc_duration"], "w": it["doc_w"], "h": it["doc_h"]})
                                                    elif mt == "audio":
                                                        m_meta_i.update({"duration": it["doc_duration"], "title": it["doc_title"], "performer": it["doc_performer"]})
                                                    entry_i = {
                                                        "id": int(sent_id) if sent_id is not None else int(time.time()),
                                                        "dir": "out",
                                                        "text": disp_t,
                                                        "ts": int(time.time()),
                                                        "media_type": mt,
                                                        "media_path": it["path"],
                                                        "media_meta": m_meta_i,
                                                        "grouped_id": grouped_id,
                                                    }
                                                    if it["rep_id"] is not None:
                                                        entry_i["reply_to"] = int(it["rep_id"])
                                                    if it["rep_txt"]:
                                                        entry_i["reply_text"] = it["rep_txt"]
                                                    if it["entities"]:
                                                        entry_i["entities"] = it["entities"]
                                                    plugin_ref._append_chat_message(
                                                        info["bot_id"], info["chat_id"], "out", disp_t,
                                                        msg_id=sent_id, reply_to=it["rep_id"], reply_text=it["rep_txt"],
                                                        ts=entry_i["ts"], force=False,
                                                        media_type=mt, media_path=it["path"], media_meta=m_meta_i,
                                                        entities=it["entities"], push_live=False, grouped_id=grouped_id,
                                                    )
                                                    plugin_ref._push_virtual_chat_entry(peer_id, entry_i, reply_mo=it["rep_mo"])
                                    except Exception as mge:
                                        err_s = str(mge)
                                        run_on_ui_thread(lambda e=err_s: BulletinHelper.show_error(f"{plugin_ref._t('chat_send_error')}: {e}"))
                                threading.Thread(target=_send_batch_bg, daemon=True).start()

                            def _send_bg():
                                try:
                                    res = None
                                    display_txt = txt
                                    m_type = None
                                    m_path = None
                                    m_meta = {}
                                    local_path = f_path
                                    local_exists = f_exists
                                    if not local_exists and (has_doc or has_photo) and local_path:
                                        try:
                                            FileLoaderCls = find_class("org.telegram.messenger.FileLoader")
                                            cur_acc_dl = int(UserConfigCls.selectedAccount)
                                            dl_attach = sp.document if has_doc else None
                                            if FileLoaderCls is not None and dl_attach is not None:
                                                fl_dl = FileLoaderCls.getInstance(jint(cur_acc_dl))
                                                pass
                                                run_on_ui_thread(lambda: fl_dl.loadFile(dl_attach, sp.parentObject or dl_attach, jint(FileLoaderCls.PRIORITY_HIGH), jint(1)))
                                                deadline = time.time() + 18.0
                                                while time.time() < deadline:
                                                    if os.path.isfile(local_path) and os.path.getsize(local_path) > 0:
                                                        local_exists = True
                                                        break
                                                    for use_cache in (True, False):
                                                        try:
                                                            jf2 = fl_dl.getPathToAttach(dl_attach, use_cache)
                                                            if jf2 is not None:
                                                                c2 = str(jf2.getAbsolutePath() or "")
                                                                if c2 and os.path.isfile(c2) and os.path.getsize(c2) > 0:
                                                                    local_path = c2
                                                                    local_exists = True
                                                                    break
                                                        except Exception:
                                                            pass
                                                    if local_exists:
                                                        break
                                                    time.sleep(0.25)
                                                pass
                                        except Exception as dle:
                                            pass
                                    if not any([txt, local_exists, has_loc, has_contact, has_poll, has_todo]):
                                        pass
                                        run_on_ui_thread(lambda: BulletinHelper.show_error(plugin_ref._t('chat_send_error')))
                                        return
                                    if has_loc:
                                        geo = getattr(sp.location, "geo", None)
                                        lat = float(getattr(geo, "lat", 0.0) or 0.0) if geo is not None else 0.0
                                        lon = float(getattr(geo, "_long", 0.0) or 0.0) if geo is not None else 0.0
                                        v_title = str(getattr(sp.location, "title", "") or "")
                                        v_addr = str(getattr(sp.location, "address", "") or "")
                                        payload = {"chat_id": info["chat_id"], "latitude": lat, "longitude": lon}
                                        if rep_id is not None:
                                            payload["reply_to_message_id"] = int(rep_id)
                                        if v_title and v_addr:
                                            payload["title"] = v_title
                                            payload["address"] = v_addr
                                            res = plugin_ref._tg_api_post(token, "sendVenue", payload, timeout=20)
                                        else:
                                            res = plugin_ref._tg_api_post(token, "sendLocation", payload, timeout=20)
                                        m_type = "geo"
                                        m_meta = {"lat": lat, "lon": lon}
                                        _loc_lbl = plugin_ref._t('chat_media_location')
                                        display_txt = f"[{_loc_lbl}: {v_title}]" if v_title else f"[{_loc_lbl}]"
                                    elif has_contact:
                                        phone = str(getattr(sp.user, "phone", "") or "")
                                        fn = str(getattr(sp.user, "first_name", "") or "").strip() or plugin_ref._t('chat_media_contact')
                                        ln = str(getattr(sp.user, "last_name", "") or "").strip()
                                        payload = {"chat_id": info["chat_id"], "phone_number": phone, "first_name": fn}
                                        if ln:
                                            payload["last_name"] = ln
                                        if rep_id is not None:
                                            payload["reply_to_message_id"] = int(rep_id)
                                        res = plugin_ref._tg_api_post(token, "sendContact", payload, timeout=20)
                                        m_type = "contact"
                                        m_meta = {"phone": phone, "first_name": fn, "last_name": ln}
                                        display_txt = f"[{plugin_ref._t('chat_media_contact')}: {fn} {ln}]".strip()
                                    elif has_poll:
                                        pobj = getattr(sp.poll, "poll", None)
                                        q_obj = getattr(pobj, "question", None)
                                        q_txt = str(getattr(q_obj, "text", q_obj) or plugin_ref._t('chat_media_poll'))
                                        opts = []
                                        answers = getattr(pobj, "answers", None)
                                        if answers is not None:
                                            for i in range(int(answers.size())):
                                                ans = answers.get(i)
                                                t_obj = getattr(ans, "text", None)
                                                opts.append(str(getattr(t_obj, "text", t_obj) or ""))
                                        opts = [o for o in opts if o]
                                        payload = {"chat_id": info["chat_id"], "question": q_txt, "options": opts}
                                        if bool(getattr(pobj, "multiple_choice", False)):
                                            payload["allows_multiple_answers"] = True
                                        if bool(getattr(pobj, "public_voters", False)):
                                            payload["is_anonymous"] = False
                                        if rep_id is not None:
                                            payload["reply_to_message_id"] = int(rep_id)
                                        res = plugin_ref._tg_api_post(token, "sendPoll", payload, timeout=20)
                                        m_type = "poll"
                                        m_meta = {
                                            "question": q_txt,
                                            "options": [{"text": o, "voters": 0} for o in opts],
                                            "multiple": bool(getattr(pobj, "multiple_choice", False)),
                                            "quiz": bool(getattr(pobj, "quiz", False)),
                                            "public_voters": bool(getattr(pobj, "public_voters", False)),
                                            "closed": False,
                                            "total_voters": 0,
                                        }
                                        display_txt = f"[{plugin_ref._t('chat_media_poll')}: {q_txt}]"
                                    elif has_todo:
                                        t_obj = getattr(sp.todo, "todo", None)
                                        title_o = getattr(t_obj, "title", None)
                                        title_txt = str(getattr(title_o, "text", title_o) or plugin_ref._t('chat_media_checklist'))
                                        todo_items = []
                                        lines = [title_txt]
                                        items = getattr(t_obj, "list", None)
                                        if items is not None:
                                            for i in range(int(items.size())):
                                                it = items.get(i)
                                                it_t = getattr(it, "title", None)
                                                it_txt = str(getattr(it_t, "text", it_t) or "")
                                                it_id = int(getattr(it, "id", i + 1) or (i + 1))
                                                todo_items.append({"id": it_id, "text": it_txt, "done": False})
                                                lines.append(f"☐ {it_txt}")
                                        display_txt = f"[{plugin_ref._t('chat_media_checklist')}: {title_txt}]"
                                        m_type = "todo"
                                        m_meta = {
                                            "title": title_txt,
                                            "items": todo_items,
                                            "others_can_append": bool(getattr(t_obj, "others_can_append", False)),
                                            "others_can_complete": bool(getattr(t_obj, "others_can_complete", False)),
                                        }
                                        cl_payload = {
                                            "chat_id": info["chat_id"],
                                            "checklist": {
                                                "title": title_txt,
                                                "tasks": [{"id": it["id"], "text": it["text"]} for it in todo_items],
                                            },
                                        }
                                        if rep_id is not None:
                                            cl_payload["reply_to_message_id"] = int(rep_id)
                                        try:
                                            res = plugin_ref._tg_api_post(token, "sendChecklist", cl_payload, timeout=20)
                                        except Exception as cle:
                                            pass
                                            fb_text = "\n".join(lines)
                                            fb_payload = {"chat_id": info["chat_id"], "text": fb_text}
                                            if rep_id is not None:
                                                fb_payload["reply_to_message_id"] = int(rep_id)
                                            res = plugin_ref._tg_api_post(token, "sendMessage", fb_payload, timeout=20)
                                    elif local_exists:
                                        low = local_path.lower()
                                        try:
                                            _fsize = int(os.path.getsize(local_path))
                                        except Exception:
                                            _fsize = 0
                                        pass
                                        if _fsize > 50 * 1024 * 1024:
                                            _mb = round(_fsize / (1024 * 1024), 1)
                                            pass
                                            run_on_ui_thread(lambda mb=_mb: BulletinHelper.show_error(plugin_ref._t('chat_file_too_large', mb=mb)))
                                            return
                                        fields = {"chat_id": str(info["chat_id"])}
                                        if txt:
                                            fields["caption"] = txt
                                            if out_entities:
                                                fields["caption_entities"] = json.dumps(out_entities, ensure_ascii=False)
                                        if rep_id is not None:
                                            fields["reply_to_message_id"] = str(int(rep_id))
                                        m_path = local_path
                                        m_meta = {"mime": doc_mime, "caption": txt, "filename": doc_fname or os.path.basename(local_path), "size": _fsize}
                                        _up_timeout = 120 if _fsize > 5 * 1024 * 1024 else 45
                                        if has_photo or low.endswith((".jpg", ".jpeg", ".png")):
                                            res = plugin_ref._tg_api_multipart(token, "sendPhoto", fields, "photo", local_path, timeout=_up_timeout)
                                            m_type = "photo"
                                            _ph_lbl = plugin_ref._t('chat_media_photo')
                                            display_txt = f"[{_ph_lbl}]\n{txt}" if txt else f"[{_ph_lbl}]"
                                        elif is_sticker or low.endswith((".webp", ".tgs", ".webm")) or doc_mime in ("image/webp", "application/x-tgsticker", "video/webm"):
                                            fields.pop("caption", None)
                                            fields.pop("caption_entities", None)
                                            res = plugin_ref._tg_api_multipart(token, "sendSticker", fields, "sticker", local_path, timeout=_up_timeout)
                                            m_type = "sticker"
                                            display_txt = f"[{plugin_ref._t('chat_media_sticker')}]"
                                        elif is_animated or doc_mime == "image/gif" or low.endswith(".gif"):
                                            res = plugin_ref._tg_api_multipart(token, "sendAnimation", fields, "animation", local_path, timeout=_up_timeout)
                                            m_type = "gif"
                                            display_txt = f"[GIF]\n{txt}" if txt else "[GIF]"
                                        elif is_voice or low.endswith((".ogg", ".oga")) or doc_mime == "audio/ogg":
                                            if doc_duration:
                                                fields["duration"] = str(int(doc_duration))
                                            res = plugin_ref._tg_api_multipart(token, "sendVoice", fields, "voice", local_path, timeout=_up_timeout)
                                            m_type = "voice"
                                            m_meta["duration"] = doc_duration
                                            _v_lbl = plugin_ref._t('chat_media_voice')
                                            display_txt = f"[{_v_lbl}]\n{txt}" if txt else f"[{_v_lbl}]"
                                        elif is_audio or low.endswith((".mp3", ".m4a", ".flac", ".wav")) or doc_mime.startswith("audio/"):
                                            if doc_duration:
                                                fields["duration"] = str(int(doc_duration))
                                            if doc_title:
                                                fields["title"] = str(doc_title)
                                            if doc_performer:
                                                fields["performer"] = str(doc_performer)
                                            res = plugin_ref._tg_api_multipart(token, "sendAudio", fields, "audio", local_path, timeout=_up_timeout)
                                            m_type = "audio"
                                            m_meta.update({"duration": doc_duration, "title": doc_title, "performer": doc_performer})
                                            label = f"{doc_performer} - {doc_title}".strip(" -") or os.path.basename(local_path)
                                            _a_lbl = plugin_ref._t('chat_media_audio')
                                            display_txt = f"[{_a_lbl}: {label}]\n{txt}" if txt else f"[{_a_lbl}: {label}]"
                                        elif is_video_note or "round_video_" in os.path.basename(local_path).lower():
                                            fields.pop("caption", None)
                                            fields.pop("caption_entities", None)
                                            if doc_duration:
                                                fields["duration"] = str(int(doc_duration))
                                            if doc_w:
                                                fields["length"] = str(int(min(doc_w, doc_h or doc_w)))
                                            res = plugin_ref._tg_api_multipart(token, "sendVideoNote", fields, "video_note", local_path)
                                            m_type = "video_note"
                                            m_meta.update({"duration": doc_duration, "w": doc_w or 384, "h": doc_h or 384})
                                            display_txt = f"[{plugin_ref._t('chat_media_video_note')}]"
                                        elif low.endswith((".mp4", ".mov")) or doc_mime.startswith("video/"):
                                            res = plugin_ref._tg_api_multipart(token, "sendVideo", fields, "video", local_path)
                                            m_type = "video"
                                            m_meta.update({"duration": doc_duration, "w": doc_w, "h": doc_h})
                                            _vid_lbl = plugin_ref._t('chat_media_video')
                                            display_txt = f"[{_vid_lbl}]\n{txt}" if txt else f"[{_vid_lbl}]"
                                        else:
                                            res = plugin_ref._tg_api_multipart(token, "sendDocument", fields, "document", local_path)
                                            m_type = "document"
                                            fname = doc_fname or os.path.basename(local_path)
                                            _doc_lbl = plugin_ref._t('chat_media_document')
                                            display_txt = f"[{_doc_lbl}: {fname}]\n{txt}" if txt else f"[{_doc_lbl}: {fname}]"
                                    elif txt:
                                        payload = {"chat_id": info["chat_id"], "text": txt}
                                        if rep_id is not None:
                                            payload["reply_to_message_id"] = int(rep_id)
                                        if out_entities:
                                            payload["entities"] = out_entities
                                        if rich_obj is not None:
                                            try:
                                                rm_payload = {"chat_id": info["chat_id"], "rich_message": {"html": f"<p>{_html.escape(txt)}</p>"}}
                                                if rep_id is not None:
                                                    rm_payload["reply_to_message_id"] = int(rep_id)
                                                res = plugin_ref._tg_api_post(token, "sendRichMessage", rm_payload, timeout=20)
                                                pass
                                            except Exception as rme:
                                                pass
                                                res = plugin_ref._tg_api_post(token, "sendMessage", payload, timeout=20)
                                        else:
                                            res = plugin_ref._tg_api_post(token, "sendMessage", payload, timeout=20)
                                    else:
                                        return
                                    sent_id = res.get("message_id") if isinstance(res, dict) else None
                                    pass
                                    entry = {
                                        "id": int(sent_id) if sent_id is not None else int(time.time()),
                                        "dir": "out",
                                        "text": display_txt,
                                        "ts": int(time.time()),
                                    }
                                    if rep_id is not None:
                                        entry["reply_to"] = int(rep_id)
                                    if rep_txt:
                                        entry["reply_text"] = rep_txt
                                    if m_type:
                                        entry["media_type"] = m_type
                                    if m_path:
                                        entry["media_path"] = m_path
                                    if m_meta:
                                        entry["media_meta"] = m_meta
                                    if out_entities:
                                        entry["entities"] = out_entities
                                    plugin_ref._append_chat_message(
                                        info["bot_id"], info["chat_id"], "out", display_txt,
                                        msg_id=sent_id, reply_to=rep_id, reply_text=rep_txt,
                                        ts=entry["ts"], force=False,
                                        media_type=m_type, media_path=m_path, media_meta=m_meta,
                                        entities=out_entities, push_live=False,
                                    )
                                    plugin_ref._push_virtual_chat_entry(peer_id, entry, reply_mo=rep_mo)
                                except Exception as se:
                                    err_s = str(se)
                                    pass
                                    run_on_ui_thread(lambda e=err_s: BulletinHelper.show_error(f"{plugin_ref._t('chat_send_error')}: {e}"))

                            if _is_album_candidate() and f_exists:
                                lock_a = getattr(plugin_ref, "_vchat_album_lock", None)
                                if lock_a is None:
                                    lock_a = threading.Lock()
                                    plugin_ref._vchat_album_lock = lock_a
                                with lock_a:
                                    buf_map = getattr(plugin_ref, "_vchat_album_buffers", None)
                                    if not isinstance(buf_map, dict):
                                        buf_map = {}
                                        plugin_ref._vchat_album_buffers = buf_map
                                    batch_key = int(peer_id)
                                    is_first = batch_key not in buf_map
                                    if is_first:
                                        buf_map[batch_key] = []
                                    buf_map[batch_key].append({
                                        "path": f_path,
                                        "txt": txt,
                                        "entities": out_entities,
                                        "rep_id": rep_id,
                                        "rep_txt": rep_txt,
                                        "rep_mo": rep_mo,
                                        "doc_mime": doc_mime,
                                        "doc_fname": doc_fname,
                                        "doc_duration": doc_duration,
                                        "doc_title": doc_title,
                                        "doc_performer": doc_performer,
                                        "doc_w": doc_w,
                                        "doc_h": doc_h,
                                        "detect_type": _detect_album_type,
                                        "send_single": _send_bg,
                                    })
                                if is_first:
                                    run_on_ui_thread(lambda bk=batch_key: _flush_album(bk), 380)
                            else:
                                threading.Thread(target=_send_bg, daemon=True).start()
                        except Exception:
                            pass

                self._vchat_hook_refs.append(self.hook_method(send_m, _VChatSendHook()))
            if mdc_jcls is not None:
                try:
                    for m in mdc_jcls.getDeclaredMethods():
                        if str(m.getName()) == "saveDraft" and len(m.getParameterTypes()) >= 2:
                            m.setAccessible(True)
                            class _VChatDraftHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        if _get_vchat(int(param.args[0])):
                                            param.setResult(None)
                                            pass
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatDraftHook()))
                    pass
                except Exception as de:
                    pass
            try:
                if mc_jcls is not None:
                    for m in mc_jcls.getDeclaredMethods():
                        if str(m.getName()) == "deleteMessages" and len(m.getParameterTypes()) >= 6:
                            m.setAccessible(True)
                            pass

                            class _VChatDelHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        d_id = int(param.args[3])
                                        info = _get_vchat(d_id)
                                        if not info:
                                            return
                                        ids_list = param.args[0]
                                        token = info.get("token") or ""
                                        if not token or ids_list is None:
                                            return
                                        mids = [int(ids_list.get(i)) for i in range(int(ids_list.size()))]
                                        real_mids = []
                                        for mid in mids:
                                            try:
                                                rmid = plugin_ref._resolve_real_msg_id(d_id, mid)
                                            except Exception:
                                                rmid = mid
                                            real_mids.append(rmid)

                                        def _del_bg():
                                            for rmid in real_mids:
                                                if 0 < rmid < 900000:
                                                    try:
                                                        plugin_ref._tg_api_post(token, "deleteMessage", {"chat_id": info["chat_id"], "message_id": rmid}, timeout=12)
                                                    except Exception:
                                                        pass
                                            try:
                                                plugin_ref._delete_chat_messages(info["bot_id"], info["chat_id"], list(set(mids) | set(real_mids)))
                                            except Exception:
                                                pass
                                        threading.Thread(target=_del_bg, daemon=True).start()
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatDelHook()))
                            break
            except Exception as e:
                pass
            try:
                il_jcls = _reflect_cls("org.telegram.messenger.ImageLocation")
                if il_jcls is not None:
                    for m in il_jcls.getDeclaredMethods():
                        if str(m.getName()) == "getForUser" and len(m.getParameterTypes()) == 3:
                            m.setAccessible(True)
                            pass

                            class _VChatAvatarHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        u_obj = param.args[1]
                                        if u_obj is None:
                                            return
                                        u_id = int(getattr(u_obj, "id", 0))
                                        info = _get_vchat(u_id)
                                        if not info:
                                            return
                                        acc = int(param.args[0])
                                        real_u = MessagesControllerCls.getInstance(jint(acc)).getUser(jlong(int(info["chat_id"])))
                                        if real_u is not None and real_u.photo is not None:
                                            param.args[1] = real_u
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatAvatarHook()))
                            break
            except Exception as e:
                pass
            try:
                fl_jcls = _reflect_cls("org.telegram.messenger.FileLoader")
                JavaFileCls = find_class("java.io.File")
                if fl_jcls is not None and JavaFileCls is not None:
                    for m in fl_jcls.getDeclaredMethods():
                        if str(m.getName()) == "getPathToAttach" and len(m.getParameterTypes()) == 6:
                            m.setAccessible(True)
                            pass
                            _fp_hits = [0]

                            class _VChatFilePathHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        mpaths = getattr(plugin_ref, "_vchat_media_paths", None)
                                        if not mpaths:
                                            return
                                        attach = param.args[0]
                                        if attach is None:
                                            return
                                        key = None
                                        if hasattr(attach, "id"):
                                            key = int(getattr(attach, "id", 0) or 0)
                                        elif hasattr(attach, "volume_id"):
                                            key = int(getattr(attach, "volume_id", 0) or 0)
                                        elif hasattr(attach, "location") and attach.location is not None:
                                            key = int(getattr(attach.location, "volume_id", 0) or 0)
                                        if key and key in mpaths:
                                            lp = mpaths[key]
                                            if lp and os.path.isfile(lp):
                                                if _fp_hits[0] < 5:
                                                    _fp_hits[0] += 1
                                                    pass
                                                param.setResult(JavaFileCls(lp))
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatFilePathHook()))
                            break
            except Exception as e:
                pass
            try:
                il_jcls2 = _reflect_cls("org.telegram.messenger.ImageLocation")
                ImageLocationCls = find_class("org.telegram.messenger.ImageLocation")
                if il_jcls2 is not None and ImageLocationCls is not None:
                    for m in il_jcls2.getDeclaredMethods():
                        if str(m.getName()) == "getForPhoto" and len(m.getParameterTypes()) == 2:
                            m.setAccessible(True)
                            pass
                            _pl_hits = [0]
                            class _VChatPhotoLocHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        mpaths = getattr(plugin_ref, "_vchat_media_paths", None)
                                        if not mpaths:
                                            return
                                        ps_obj = param.args[0]
                                        ph_obj = param.args[1]
                                        key = None
                                        if ph_obj is not None and hasattr(ph_obj, "id"):
                                            key = int(getattr(ph_obj, "id", 0) or 0)
                                        if (not key or key not in mpaths) and ps_obj is not None and hasattr(ps_obj, "location") and ps_obj.location is not None:
                                            key = int(getattr(ps_obj.location, "volume_id", 0) or 0)
                                        if key and key in mpaths:
                                            lp = mpaths[key]
                                            if lp and os.path.isfile(lp):
                                                if _pl_hits[0] < 5:
                                                    _pl_hits[0] += 1
                                                    pass
                                                param.setResult(ImageLocationCls.getForPath(lp))
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatPhotoLocHook()))
                            break
            except Exception as e:
                pass
            try:
                if sh_jcls is not None:
                    for m in sh_jcls.getDeclaredMethods():
                        if str(m.getName()) == "sendReaction" and len(m.getParameterTypes()) == 7:
                            m.setAccessible(True)
                            pass

                            class _VChatReactionHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        mo = param.args[0]
                                        if mo is None:
                                            return
                                        d_id = int(mo.getDialogId())
                                        info = _get_vchat(d_id)
                                        if not info:
                                            return
                                        param.setResult(None)
                                        mid = int(mo.getId())
                                        vis_list = param.args[1]
                                        cb = param.args[6]
                                        token = info.get("token") or ""
                                        if not token:
                                            return
                                        api_reacts = []
                                        stored = []
                                        if vis_list is not None:
                                            for i in range(int(vis_list.size())):
                                                vr = vis_list.get(i)
                                                if vr is None:
                                                    continue
                                                doc_id = int(getattr(vr, "documentId", 0) or 0)
                                                emoj = str(getattr(vr, "emojicon", "") or "")
                                                if doc_id:
                                                    api_reacts.append({"type": "custom_emoji", "custom_emoji_id": str(doc_id)})
                                                    stored.append({"type": "custom_emoji", "custom_emoji_id": str(doc_id), "count": 1, "chosen": True})
                                                elif emoj:
                                                    api_reacts.append({"type": "emoji", "emoji": emoj})
                                                    stored.append({"type": "emoji", "emoji": emoj, "count": 1, "chosen": True})
                                        pass
                                        plugin_ref._apply_tl_reactions(mo.messageOwner, stored)
                                        plugin_ref._refresh_live_message_reactions(d_id, mid, stored)
                                        plugin_ref._update_saved_reactions(info["bot_id"], info["chat_id"], mid, stored, source="out")
                                        if cb is not None:
                                            try:
                                                run_on_ui_thread(lambda r=cb: r.run())
                                            except Exception:
                                                pass

                                        def _send_r():
                                            try:
                                                real_mid = plugin_ref._resolve_real_msg_id(d_id, mid)
                                                payload = {"chat_id": info["chat_id"], "message_id": real_mid, "reaction": api_reacts}
                                                plugin_ref._tg_api_post(token, "setMessageReaction", payload, timeout=12)
                                                pass
                                            except Exception as rerr:
                                                err_s = str(rerr)
                                                pass
                                                run_on_ui_thread(lambda e=err_s: BulletinHelper.show_error(plugin_ref._t('chat_reaction_error', error=e)))
                                        threading.Thread(target=_send_r, daemon=True).start()
                                    except Exception as he:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatReactionHook()))
                            break
            except Exception as e:
                pass
            try:
                il_jcls3 = _reflect_cls("org.telegram.messenger.ImageLocation")
                ImageLocationCls3 = find_class("org.telegram.messenger.ImageLocation")
                if il_jcls3 is not None and ImageLocationCls3 is not None:
                    for m in il_jcls3.getDeclaredMethods():
                        if str(m.getName()) == "getForDocument" and len(m.getParameterTypes()) == 1:
                            m.setAccessible(True)
                            pass
                            _dl_hits = [0]
                            class _VChatDocLocHook(MethodHook):
                                def before_hooked_method(self, param):
                                    try:
                                        mpaths = getattr(plugin_ref, "_vchat_media_paths", None)
                                        if not mpaths:
                                            return
                                        doc_obj = param.args[0]
                                        if doc_obj is None or not hasattr(doc_obj, "id"):
                                            return
                                        key = int(getattr(doc_obj, "id", 0) or 0)
                                        if key and key in mpaths:
                                            lp = mpaths[key]
                                            if lp and os.path.isfile(lp):
                                                low_lp = lp.lower()
                                                if low_lp.endswith((".webp", ".webm")):
                                                    if _dl_hits[0] < 5:
                                                        _dl_hits[0] += 1
                                                        pass
                                                    param.setResult(ImageLocationCls3.getForPath(lp))
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatDocLocHook()))
                            break
            except Exception as e:
                pass
            try:
                cmc_jcls = _reflect_cls("org.telegram.ui.Cells.ChatMessageCell")
                if cmc_jcls is not None:
                    for m in cmc_jcls.getDeclaredMethods():
                        if str(m.getName()) == "updateButtonState" and len(m.getParameterTypes()) == 3:
                            m.setAccessible(True)
                            pass
                            class _VChatGifSpinnerHook(MethodHook):
                                def after_hooked_method(self, param):
                                    try:
                                        cell = param.thisObject
                                        if cell is None:
                                            return
                                        mo = cell.getMessageObject()
                                        if mo is None:
                                            return
                                        d_id = int(mo.getDialogId())
                                        if not _get_vchat(d_id):
                                            return
                                        m_type_i = int(getattr(mo, "type", -1))
                                        if m_type_i in (1, 3, 5, 8, 9) and (bool(getattr(mo, "mediaExists", False)) or bool(getattr(mo, "attachPathExists", False))):
                                            rp = get_private_field(cell, "radialProgress")
                                            vrp = get_private_field(cell, "videoRadialProgress")
                                            if rp is not None:
                                                rp.setIcon(jint(4), False, False)
                                                rp.setMiniIcon(jint(4), False, False)
                                                rp.setProgress(1.0, False)
                                            if vrp is not None:
                                                vrp.setIcon(jint(4), False, False)
                                                vrp.setMiniIcon(jint(4), False, False)
                                                vrp.setProgress(1.0, False)
                                            try:
                                                f_bs = cmc_jcls.getDeclaredField("buttonState")
                                                f_bs.setAccessible(True)
                                                f_bs.setInt(cell, jint(-1))
                                            except Exception:
                                                pass
                                            try:
                                                f_mp = cmc_jcls.getDeclaredField("hasMiniProgress")
                                                f_mp.setAccessible(True)
                                                f_mp.setInt(cell, jint(0))
                                            except Exception:
                                                pass
                                    except Exception:
                                        pass
                            self._vchat_hook_refs.append(self.hook_method(m, _VChatGifSpinnerHook()))
                            break
            except Exception as e:
                pass
            self._vchat_hooks_installed = len(self._vchat_hook_refs) >= 2
            pass
            return self._vchat_hooks_installed
        except Exception:
            return False

    def _resolve_real_msg_id(self, virtual_uid, display_id):
        try:
            rmap = getattr(self, "_vchat_real_msg_ids", None)
            if rmap:
                return int(rmap.get((int(virtual_uid), int(display_id)), int(display_id)))
        except Exception:
            pass
        return int(display_id)

    def _apply_tl_reactions(self, msg_owner, reactions_list):
        if msg_owner is None:
            return
        TLRPC = find_class("org.telegram.tgnet.TLRPC")
        if TLRPC is None:
            return
        mr = TLRPC.TL_messageReactions()
        added = 0
        for r in (reactions_list or []):
            if not isinstance(r, dict):
                continue
            rc = TLRPC.TL_reactionCount()
            if r.get("type") == "custom_emoji" and r.get("custom_emoji_id"):
                ce = TLRPC.TL_reactionCustomEmoji()
                ce.document_id = jlong(int(r["custom_emoji_id"]))
                rc.reaction = ce
            elif r.get("emoji"):
                em = TLRPC.TL_reactionEmoji()
                em.emoticon = str(r["emoji"])
                rc.reaction = em
            else:
                continue
            rc.count = jint(int(r.get("count") or 1))
            if r.get("chosen"):
                rc.flags = jint(rc.flags | 1)
                rc.chosen_order = jint(added)
            mr.results.add(rc)
            added += 1
        if added > 0:
            msg_owner.reactions = mr
            msg_owner.flags = jint(int(msg_owner.flags) | 1048576)
        else:
            msg_owner.reactions = None
            msg_owner.flags = jint(int(msg_owner.flags) & ~1048576)

    def _refresh_live_message_reactions(self, virtual_uid, msg_id, reactions_list):
        def _ui():
            try:
                cur_f = get_last_fragment()
                if cur_f is None or "ChatActivity" not in str(cur_f.getClass().getSimpleName()):
                    return
                if int(cur_f.getDialogId()) != int(virtual_uid):
                    return
                msgs = get_private_field(cur_f, "messages")
                if msgs is not None:
                    for i in range(int(msgs.size())):
                        mo = msgs.get(i)
                        if mo is not None and int(mo.getId()) == int(msg_id):
                            self._apply_tl_reactions(mo.messageOwner, reactions_list)
                            try:
                                mo.resetLayout()
                            except Exception:
                                pass
                            break
                ad = get_private_field(cur_f, "chatAdapter")
                if ad is not None:
                    ad.notifyDataSetChanged()
            except Exception as e:
                pass
        run_on_ui_thread(_ui)

    def _update_saved_reactions(self, bot_id, chat_id, msg_id, reactions_list, source="out"):
        try:
            p = self._get_chat_history_path(bot_id, chat_id)
            if not p or not os.path.isfile(p):
                return
            lines = []
            merged_out = list(reactions_list or [])
            with self._get_chat_io_lock():
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        s = line.strip()
                        if not s:
                            continue
                        try:
                            obj = json.loads(s)
                            if isinstance(obj, dict) and obj.get("id") is not None and int(obj.get("id")) == int(msg_id):
                                existing = [r for r in (obj.get("reactions") or []) if isinstance(r, dict)]
                                kept = []
                                if source == "out":
                                    for r in existing:
                                        if not r.get("chosen"):
                                            kept.append(r)
                                    merged = kept + [dict(r, chosen=True) for r in (reactions_list or [])]
                                else:
                                    for r in existing:
                                        if r.get("chosen"):
                                            kept.append(r)
                                    merged = kept + [dict(r, chosen=False) for r in (reactions_list or [])]
                                agg = {}
                                order = []
                                for r in merged:
                                    k = (r.get("type"), r.get("emoji") or r.get("custom_emoji_id"))
                                    if k not in agg:
                                        agg[k] = dict(r, count=int(r.get("count") or 1))
                                        order.append(k)
                                    else:
                                        agg[k]["count"] = int(agg[k]["count"]) + int(r.get("count") or 1)
                                        if r.get("chosen"):
                                            agg[k]["chosen"] = True
                                merged_out = [agg[k] for k in order]
                                obj["reactions"] = merged_out
                                lines.append(json.dumps(obj, ensure_ascii=False))
                                continue
                        except Exception:
                            pass
                        lines.append(s)
                with open(p, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + ("\n" if lines else ""))
            vuid = self._virtual_uid_for(bot_id, chat_id)
            self._refresh_live_message_reactions(vuid, msg_id, merged_out)
        except Exception as e:
            pass

    def _handle_incoming_message_reaction(self, bot_id, mr):
        try:
            chat = mr.get("chat") or {}
            chat_id = chat.get("id")
            msg_id = mr.get("message_id")
            if not chat_id or msg_id is None:
                return
            new_r = mr.get("new_reaction") or []
            parsed = []
            for r in new_r:
                if not isinstance(r, dict):
                    continue
                if r.get("type") == "custom_emoji" and r.get("custom_emoji_id"):
                    parsed.append({"type": "custom_emoji", "custom_emoji_id": str(r["custom_emoji_id"]), "count": 1, "chosen": False})
                elif r.get("type") == "emoji" and r.get("emoji"):
                    parsed.append({"type": "emoji", "emoji": str(r["emoji"]), "count": 1, "chosen": False})
            pass
            self._update_saved_reactions(bot_id, chat_id, int(msg_id), parsed, source="in")
        except Exception as e:
            pass

    def _push_virtual_chat_entry(self, virtual_uid, entry, reply_mo=None):
        try:
            NotificationCenterCls = find_class("org.telegram.messenger.NotificationCenter")
            UserConfigCls = find_class("org.telegram.messenger.UserConfig")
            ArrayListCls = find_class("java.util.ArrayList")
            if not all([NotificationCenterCls, UserConfigCls, ArrayListCls]):
                return
            cur_acc = int(UserConfigCls.selectedAccount)
            my_uid = int(UserConfigCls.getInstance(jint(cur_acc)).getClientUserId())
            mo = self._build_tl_message_object(cur_acc, virtual_uid, my_uid, entry, fallback_id=int(time.time()))
            if mo is None:
                return
            if reply_mo is not None:
                try:
                    mo.replyMessageObject = reply_mo
                except Exception:
                    pass
            arr = ArrayListCls()
            arr.add(mo)
            def _post():
                try:
                    cur_f = get_last_fragment()
                    is_ca = cur_f is not None and "ChatActivity" in str(cur_f.getClass().getSimpleName())
                    before_n = -1
                    if is_ca:
                        try:
                            msgs_b = get_private_field(cur_f, "messages")
                            before_n = int(msgs_b.size()) if msgs_b is not None else -1
                            if msgs_b is not None and before_n > 0:
                                cur_max = 0
                                for ii in range(min(before_n, 20)):
                                    try:
                                        m_cand = msgs_b.get(ii)
                                        if m_cand is not None:
                                            cid = int(m_cand.getId())
                                            if cid > cur_max:
                                                cur_max = cid
                                    except Exception:
                                        pass
                                if int(mo.getId()) <= cur_max:
                                    orig_id = int(mo.getId())
                                    new_id = cur_max + 1
                                    try:
                                        if not hasattr(self, "_vchat_real_msg_ids"):
                                            self._vchat_real_msg_ids = {}
                                        self._vchat_real_msg_ids[(int(virtual_uid), int(new_id))] = orig_id
                                        mo.messageOwner.id = jint(new_id)
                                        entry["id"] = new_id
                                    except Exception:
                                        pass
                        except Exception:
                            pass
                    NotificationCenterCls.getInstance(jint(cur_acc)).postNotificationNameInternal(
                        NotificationCenterCls.didReceiveNewMessages,
                        True,
                        jlong(virtual_uid), arr, False, jint(0)
                    )
                    after_n = -1
                    if is_ca:
                        try:
                            msgs_a = get_private_field(cur_f, "messages")
                            after_n = int(msgs_a.size()) if msgs_a is not None else -1
                            if after_n == before_n:
                                try:
                                    cur_f.didReceivedNotification(
                                        jint(NotificationCenterCls.didReceiveNewMessages),
                                        jint(cur_acc),
                                        jlong(virtual_uid), arr, False, jint(0)
                                    )
                                    msgs_a2 = get_private_field(cur_f, "messages")
                                    after_n = int(msgs_a2.size()) if msgs_a2 is not None else -1
                                    try:
                                        ad = get_private_field(cur_f, "chatAdapter")
                                        if ad is not None:
                                            ad.notifyDataSetChanged()
                                    except Exception:
                                        pass
                                except Exception as fe:
                                    pass
                        except Exception:
                            pass
                    self._purge_virtual_dialog(cur_acc, virtual_uid)
                    pass
                except Exception:
                    pass
            run_on_ui_thread(_post)
        except Exception as e:
            pass

    def _push_virtual_chat_message(self, bot_id, chat_id, entry):
        try:
            vchats = getattr(self, "_virtual_bot_chats", None)
            if not vchats:
                return
            vuid = self._virtual_uid_for(bot_id, chat_id)
            if vuid in vchats:
                self._push_virtual_chat_entry(vuid, entry)
        except Exception:
            pass

    def _open_bot_user_chat(self, bot_id, uid_k):
        try:
            frag = get_last_fragment()
            bot = self._get_bot(bot_id)
            save_chats = bool(bot.get("save_chats", False)) if bot else False
            pass
            if not frag or not bot:
                pass
                return
            if not self._ensure_virtual_chat_hooks():
                BulletinHelper.show_error(self._t('chat_send_error'))
                return
            users = bot.get("users") or {}
            u = users.get(str(uid_k)) or {"id": uid_k, "name": str(uid_k)}
            chat_id = u.get("id") or uid_k
            user_name = str(u.get("name") or chat_id)
            user_uname = str(u.get("username") or "").strip()
            token = self._sanitize_token(bot.get("token") or "")

            virtual_uid = self._virtual_uid_for(bot_id, chat_id)
            if not hasattr(self, "_virtual_bot_chats"):
                self._virtual_bot_chats = {}
            self._virtual_bot_chats[int(virtual_uid)] = {
                "bot_id": bot_id,
                "chat_id": chat_id,
                "token": token,
                "user_name": user_name,
                "bot_name": str(bot.get("name") or self._t('chat_bot_label')),
            }

            TLRPC = find_class("org.telegram.tgnet.TLRPC")
            MessagesControllerCls = find_class("org.telegram.messenger.MessagesController")
            UserConfigCls = find_class("org.telegram.messenger.UserConfig")
            ChatActivityCls = find_class("org.telegram.ui.ChatActivity")
            BundleCls = find_class("android.os.Bundle")
            if not all([TLRPC, MessagesControllerCls, UserConfigCls, ChatActivityCls, BundleCls]):
                pass
                return

            cur_acc = int(UserConfigCls.selectedAccount)
            fake_user = TLRPC.TL_user()
            fake_user.id = jlong(virtual_uid)
            fake_user.first_name = user_name
            fake_user.last_name = ""
            fake_user.username = user_uname
            fake_user.self = False
            fake_user.bot = False
            fake_user.contact = False
            fake_user.verified = False
            fake_user.flags = jint(0)
            try:
                fake_user.status = TLRPC.TL_userStatusEmpty()
            except Exception:
                pass
            mc_inst = MessagesControllerCls.getInstance(jint(cur_acc))
            real_user_found = False
            real_has_photo = False
            try:
                real_user = mc_inst.getUser(jlong(int(chat_id)))
                if real_user is not None:
                    real_user_found = True
                    if real_user.photo is not None:
                        real_has_photo = True
            except Exception as ae:
                pass
            mc_inst.putUser(fake_user, True)
            self._purge_virtual_dialog(cur_acc, virtual_uid)
            pass
            _bot_stopped = (not self._is_bot_running(bot_id))
            if _bot_stopped:
                run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('chat_bot_stopped_hint')))
            _b_cfg = self._get_bot(bot_id)
            if not bool(_b_cfg.get("save_chats", False) if _b_cfg else False):
                run_on_ui_thread(lambda: BulletinHelper.show_error(self._t('chat_save_off_hint')), 2200 if _bot_stopped else 0)
            args = BundleCls()
            args.putLong("user_id", jlong(virtual_uid))
            args.putBoolean("need_remove_previous_same_chat_activity", True)
            chat_act = ChatActivityCls(args)
            frag.presentFragment(chat_act)
            pass
        except Exception:
            pass
