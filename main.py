import json
import os
import random
import flet as ft
import httpx
from config import CELL_DEFINITIONS

BASE_URL = "http://192.168.68.118:8000"
OFFLINE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "offline_queue.json")

def save_offline(payload):
    queue = []
    if os.path.exists(OFFLINE_FILE):
        with open(OFFLINE_FILE, "r", encoding="utf-8") as f:
            queue = json.load(f)
    queue.append(payload)
    with open(OFFLINE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False)

def get_offline_count():
    if not os.path.exists(OFFLINE_FILE):
        return 0
    with open(OFFLINE_FILE, "r", encoding="utf-8") as f:
        return len(json.load(f))

def main(page: ft.Page):
    page.title = "تطبيق المحطات السبع"
    page.rtl = True
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20

    icons_mod = getattr(ft, "Icons", getattr(ft, "icons", None))
    colors_mod = getattr(ft, "Colors", getattr(ft, "colors", None))
    btn_cls = getattr(ft, "Button", getattr(ft, "ElevatedButton", None))

    session = {"username": "", "password": "", "role": "", "station_id": 1}

    user_input = ft.TextField(label="اسم المستخدم", value="station1", prefix_icon=icons_mod.PERSON if icons_mod else None)
    pass_input = ft.TextField(label="كلمة المرور", value="1231", password=True, can_reveal_password=True, prefix_icon=icons_mod.LOCK if icons_mod else None)
    login_status = ft.Text("", weight=ft.FontWeight.BOLD)

    def handle_login(e):
        try:
            res = httpx.post(f"{BASE_URL}/api/login", json={"username": user_input.value.strip(), "password": pass_input.value.strip()}, timeout=5.0)
            if res.status_code == 200:
                info = res.json()
                session["username"] = user_input.value.strip()
                session["password"] = pass_input.value.strip()
                session["role"] = info["role"]
                session["station_id"] = info["station_id"] if info["station_id"] != 0 else 1
                show_entry_screen()
            else:
                login_status.value = res.json().get("detail", "خطأ في الدخول")
                if colors_mod: login_status.color = colors_mod.RED
                page.update()
        except Exception:
            login_status.value = "تعذر الاتصال بالسيرفر! تأكد من تشغيل server.py."
            if colors_mod: login_status.color = colors_mod.RED
            page.update()

    def show_login_screen():
        page.clean()
        page.add(
            ft.Text("تسجيل دخول مشغلي المحطات", size=22, weight=ft.FontWeight.BOLD),
            user_input,
            pass_input,
            btn_cls("تسجيل الدخول", on_click=handle_login, width=300, height=45),
            login_status
        )

    def show_entry_screen():
        page.clean()
        is_admin = session["role"] == "Admin"
        station_dd = ft.Dropdown(
            label="المحطة",
            options=[ft.dropdown.Option(str(i), f"المحطة رقم {i}") for i in range(1, 8)],
            value=str(session["station_id"]),
            disabled=not is_admin
        )

        # إنشاء الحقول الـ 20 بأسمائها الهندسية (الحرارة، الكفاءة، الجهد... إلخ)
        cell_fields = []
        for idx, (db_col, label_text) in enumerate(CELL_DEFINITIONS):
            is_notes = (idx == 19)  # الخلية 20 للملاحظات النصية
            field = ft.TextField(
                label=label_text,
                keyboard_type=ft.KeyboardType.TEXT if is_notes else ft.KeyboardType.NUMBER,
                dense=True
            )
            cell_fields.append(field)

        status_lbl = ft.Text("", weight=ft.FontWeight.BOLD)
        offline_lbl = ft.Text(f"سجلات محفوظة محلياً بانتظار الإرسال: {get_offline_count()}", size=13)

        def fill_dummy(e):
            for idx, f in enumerate(cell_fields):
                if idx == 19:
                    f.value = "تعمل بشكل طبيعي"
                else:
                    f.value = str(round(random.uniform(10.0, 250.0), 2))
            status_lbl.value = "تم ملء جميع القراءات تجريبياً."
            if colors_mod: status_lbl.color = colors_mod.BLUE
            page.update()

        def sync_offline(e):
            if not os.path.exists(OFFLINE_FILE):
                return
            with open(OFFLINE_FILE, "r", encoding="utf-8") as f:
                queue = json.load(f)
            if not queue:
                return
            remaining = []
            sent = 0
            for item in queue:
                try:
                    r = httpx.post(f"{BASE_URL}/api/submit", json=item, timeout=5.0)
                    if r.status_code == 200:
                        sent += 1
                    else:
                        remaining.append(item)
                except Exception:
                    remaining.append(item)
            with open(OFFLINE_FILE, "w", encoding="utf-8") as f:
                json.dump(remaining, f, ensure_ascii=False)
            offline_lbl.value = f"سجلات محفوظة محلياً بانتظار الإرسال: {len(remaining)}"
            status_lbl.value = f"تمت مزامنة {sent} سجل مع السيرفر."
            if colors_mod: status_lbl.color = colors_mod.GREEN
            page.update()

        def on_submit(e):
            values = [f.value.strip() for f in cell_fields]
            if any(v == "" for v in values):
                status_lbl.value = "يرجى تعبئة جميع القراءات الـ 20."
                if colors_mod: status_lbl.color = colors_mod.RED
                page.update()
                return

            payload = {
                "username": session["username"],
                "password": session["password"],
                "station_id": int(station_dd.value),
                "cells": values
            }

            try:
                res = httpx.post(f"{BASE_URL}/api/submit", json=payload, timeout=5.0)
                if res.status_code == 200:
                    status_lbl.value = res.json()["message"]
                    if colors_mod: status_lbl.color = colors_mod.GREEN
                    for f in cell_fields: f.value = ""
                else:
                    status_lbl.value = res.json().get("detail", "خطأ في الإرسال")
                    if colors_mod: status_lbl.color = colors_mod.RED
            except Exception:
                save_offline(payload)
                for f in cell_fields: f.value = ""
                offline_lbl.value = f"سجلات محفوظة محلياً بانتظار الإرسال: {get_offline_count()}"
                status_lbl.value = "لا يوجد اتصال بالسيرفر: تم حفظ القراءة محلياً وستُرسل لاحقاً."
                if colors_mod: status_lbl.color = colors_mod.ORANGE
            page.update()

        page.add(
            ft.Row([
                ft.Text(f"مرحباً: {session['username']}", size=18, weight=ft.FontWeight.BOLD),
                btn_cls("خروج", on_click=lambda e: show_login_screen())
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            station_dd,
            ft.Row([
                btn_cls("🎲 تعبئة تجريبية", on_click=fill_dummy),
                btn_cls("🔄 مزامنة المحفوظ", on_click=sync_offline),
            ]),
            offline_lbl,
            ft.Divider(),
            *cell_fields,
            btn_cls("إرسال القراءات (20 خلية)", icon=icons_mod.SEND if icons_mod else None, on_click=on_submit, width=300, height=45),
            status_lbl
        )

    show_login_screen()

if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(target=main)