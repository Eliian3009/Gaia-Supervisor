"""core/i18n_ext.py — V195 : L10n AR/ZH.

Extension du catalogue i18n (V158/V187) avec l'arabe (ar) et le chinois
(zh). Même contrat : t(key), set_lang, fallback fr, jamais KeyError.

Les clés sont réutilisées depuis le catalogue existant (FR/EN/ES/DE).
Ce module s'enregistre dans i18n._CATALOG au chargement.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

# Ajout des catalogues AR / ZH au module i18n existant.
_AR: Dict[str, str] = {
    "ui.refresh": "تحديث",
    "ui.search": "بحث",
    "ui.close": "إغلاق",
    "ui.save": "حفظ",
    "ui.cancel": "إلغاء",
    "ui.delete": "حذف",
    "ui.load": "تحميل",
    "ui.unload": "تفريغ",
    "ui.on": "تشغيل",
    "ui.off": "إيقاف",
    "ui.status": "الحالة",
    "ui.actions": "الإجراءات",
    "ui.permissions": "الصلاحيات",
    "ui.plugins": "الإضافات",
    "ui.settings": "الإعدادات",
    "ui.help": "مساعدة",
    "ui.error": "خطأ",
    "ui.ok": "موافق",
    "ui.pending": "قيد الانتظار",
    "ui.done": "تم",
    "ui.running": "قيد التشغيل",
    "ui.paused": "متوقف مؤقتاً",
    "ui.unknown": "غير معروف",
    "state.nominal": "طبيعي",
    "state.degraded": "متدهور",
    "state.critical": "حرج",
    "state.online": "متصل",
    "state.offline": "غير متصل",
    "state.up": "نشط",
    "state.down": "غير نشط",
    "action.allume_lumiere": "تشغيل الضوء",
    "action.eteint_lumiere": "إطفاء الضوء",
    "action.envoie_mail": "إرسال بريد",
    "action.ajoute_rdv": "إضافة موعد",
    "action.generer_3d": "إنشاء كائن ثلاثي الأبعاد",
    "action.scan_reseau": "مسح الشبكة",
    "action.lance_backup": "تشغيل النسخ الاحتياطي",
    "action.diagnostic": "تشغيل التشخيص",
    "msg.backup_ok": "اكتمل النسخ ({n} ملفات)",
    "msg.backup_stale": "آخر نسخة منذ {jours} يوم",
    "msg.plugin_loaded": "تم تحميل الإضافة: {name}",
    "msg.plugin_unloaded": "تم تفريغ الإضافة: {name}",
    "msg.peer_down": "العقدة البعيدة غير متصلة",
    "msg.peer_up": "العقدة البعيدة متصلة",
    "msg.rule_created": "تم إنشاء القاعدة: {nom}",
    "msg.mem_recorded": "تم تذكر الحدث",
}

_ZH: Dict[str, str] = {
    "ui.refresh": "刷新",
    "ui.search": "搜索",
    "ui.close": "关闭",
    "ui.save": "保存",
    "ui.cancel": "取消",
    "ui.delete": "删除",
    "ui.load": "加载",
    "ui.unload": "卸载",
    "ui.on": "开",
    "ui.off": "关",
    "ui.status": "状态",
    "ui.actions": "操作",
    "ui.permissions": "权限",
    "ui.plugins": "插件",
    "ui.settings": "设置",
    "ui.help": "帮助",
    "ui.error": "错误",
    "ui.ok": "确定",
    "ui.pending": "待处理",
    "ui.done": "完成",
    "ui.running": "运行中",
    "ui.paused": "已暂停",
    "ui.unknown": "未知",
    "state.nominal": "正常",
    "state.degraded": "降级",
    "state.critical": "严重",
    "state.online": "在线",
    "state.offline": "离线",
    "state.up": "活跃",
    "state.down": "不活跃",
    "action.allume_lumiere": "开灯",
    "action.eteint_lumiere": "关灯",
    "action.envoie_mail": "发送邮件",
    "action.ajoute_rdv": "添加约会",
    "action.generer_3d": "生成三维对象",
    "action.scan_reseau": "扫描网络",
    "action.lance_backup": "执行备份",
    "action.diagnostic": "执行诊断",
    "msg.backup_ok": "备份完成（{n} 个文件）",
    "msg.backup_stale": "上次备份在 {jours} 天前",
    "msg.plugin_loaded": "插件已加载：{name}",
    "msg.plugin_unloaded": "插件已卸载：{name}",
    "msg.peer_down": "远程节点离线",
    "msg.peer_up": "远程节点在线",
    "msg.rule_created": "规则已创建：{nom}",
    "msg.mem_recorded": "事件已记忆",
}


def register() -> Dict[str, Any]:
    """Enregistre AR/ZH dans i18n._CATALOG. Idempotent."""
    try:
        from core import i18n as i18n
        i18n._CATALOG.setdefault("ar", _AR)
        i18n._CATALOG.setdefault("zh", _ZH)
        # RTL pour l'arabe
        if not hasattr(i18n, "_RTL"):
            i18n._RTL = {"ar"}
        return {"ok": True, "langues": sorted(i18n._CATALOG.keys())}
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}


def status() -> Dict[str, Any]:
    return {"module": "i18n_ext.py", "extra_langues": ["ar", "zh"]}


if __name__ == "__main__":
    import json
    print(json.dumps(register(), indent=2, ensure_ascii=False))
