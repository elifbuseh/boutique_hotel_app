import customtkinter as ctk
from datetime import date, datetime, timedelta
from backend.services import hotel_service as db


def rebuild_guest_selectors(app, count: int, preset_labels=None):
    """Rebuild guest selection boxes based on desired count."""
    if not hasattr(app, "guest_selectors_frame"):
        return
    for child in app.guest_selectors_frame.winfo_children():
        child.destroy()
    app.guest_selectors = []
    values = getattr(app, "guest_selector_values", ["Misafir yok"])
    preset_labels = preset_labels or []
    for idx in range(max(1, count)):
        cb = ctk.CTkComboBox(
            app.guest_selectors_frame,
            width=220,
            font=app.font_normal,
            values=values,
            state="readonly",
        )
        cb.pack(fill="x", pady=2, padx=0)
        if idx < len(preset_labels):
            cb.set(preset_labels[idx])
        elif values:
            cb.set(values[0])
        app.guest_selectors.append(cb)
    if app.guest_selectors:
        app.combo_res_guest = app.guest_selectors[0]  # primary reference


def on_guest_count_change(app, value: str):
    """Triggered when guest count combobox changes."""
    try:
        desired = int(value)
    except Exception:
        desired = 1
    rebuild_guest_selectors(app, desired)


def create_reservations_frame(app, parent):
    """Rezervasyon Yönetimi ekranını oluşturur."""
    frame = ctk.CTkFrame(parent, corner_radius=12, fg_color=app.color_card)
    frame.columnconfigure(0, weight=1)

    # Header
    header_frame = ctk.CTkFrame(frame, fg_color="transparent")
    header_frame.pack(fill="x", padx=20, pady=(15, 5))
    header_frame.columnconfigure(0, weight=1)
    header_frame.columnconfigure(1, weight=0)

    title = ctk.CTkLabel(header_frame, text="Rezervasyon Yönetimi", font=app.font_title, text_color=app.color_text_main)
    title.grid(row=0, column=0, sticky="w")

    subtitle = ctk.CTkLabel(
        header_frame,
        text="Yeni rezervasyon oluşturun veya mevcut rezervasyonları yönetin.",
        font=app.font_subtitle,
        text_color="#6b7280"
    )
    subtitle.grid(row=1, column=0, sticky="w")

    btn_new_res = ctk.CTkButton(
        header_frame,
        text=" Yeni Rezervasyon",
        font=app.font_normal,
        fg_color=app.color_accent,
        hover_color=app.color_accent_alt,
        text_color="white",
        command=lambda: app.show_reservations_view(),
    )
    btn_new_res.grid(row=0, column=1, rowspan=2, padx=10, pady=5, sticky="e")

    # Form
    form_card = ctk.CTkFrame(frame, corner_radius=12, fg_color=app.color_panel, border_color="#d1d5db", border_width=1)
    form_card.pack(fill="x", padx=20, pady=(5, 15))

    ctk.CTkLabel(form_card, text="Rezervasyon Detayları", font=("Poppins", 14, "bold"), text_color=app.color_text_main).grid(row=0, column=0, columnspan=6, padx=15, pady=(10, 5), sticky="w")

    form_card.columnconfigure(0, weight=0)  # misafir label
    form_card.columnconfigure(1, weight=2)  # misafir selector
    form_card.columnconfigure(2, weight=0)  # oda label
    form_card.columnconfigure(3, weight=2)  # oda combobox
    form_card.columnconfigure(4, weight=0)
    form_card.columnconfigure(5, weight=1)

    row_index = 1

    lbl_guest = ctk.CTkLabel(form_card, text="Misafir(ler):", font=app.font_normal, text_color="#111827")
    lbl_guest.grid(row=row_index, column=0, padx=(15, 5), pady=8, sticky="w")
    app.guest_selectors_frame = ctk.CTkFrame(form_card, fg_color="transparent")
    app.guest_selectors_frame.grid(row=row_index, column=1, padx=(0, 15), pady=8, sticky="ew")
    app.guest_selector_values = []
    app.guest_selectors = []
    rebuild_guest_selectors(app, 1)

    lbl_room = ctk.CTkLabel(form_card, text="Oda:", font=app.font_normal, text_color="#111827")
    lbl_room.grid(row=row_index, column=2, padx=(15, 5), pady=8, sticky="w")
    app.combo_res_room = ctk.CTkComboBox(
        form_card, width=220, font=app.font_normal, values=[], state="readonly", command=app.on_room_change
    )
    app.combo_res_room.grid(row=row_index, column=3, padx=(0, 15), pady=8, sticky="ew")
    row_index += 1

    current_year = datetime.now().year
    years = [str(y) for y in range(current_year, current_year + 6)]
    months = [f"{m:02d}" for m in range(1, 13)]
    days = [f"{d:02d}" for d in range(1, 32)]

    lbl_ci_co = ctk.CTkLabel(form_card, text="Giriş / Çıkış:", font=app.font_normal, text_color="#111827")
    lbl_ci_co.grid(row=row_index, column=0, padx=(15, 5), pady=8, sticky="w")

    date_frame_combined = ctk.CTkFrame(form_card, fg_color="transparent")
    date_frame_combined.grid(row=row_index, column=1, columnspan=4, padx=(0, 15), pady=8, sticky="w")

    ctk.CTkLabel(date_frame_combined, text="Giriş:", font=app.font_normal).pack(side="left", padx=(0, 5))
    app.cb_ci_year = ctk.CTkComboBox(date_frame_combined, width=70, values=years, state="readonly", font=app.font_normal)
    app.cb_ci_year.pack(side="left", padx=2)
    app.cb_ci_month = ctk.CTkComboBox(date_frame_combined, width=55, values=months, state="readonly", font=app.font_normal)
    app.cb_ci_month.pack(side="left", padx=2)
    app.cb_ci_day = ctk.CTkComboBox(date_frame_combined, width=55, values=days, state="readonly", font=app.font_normal)
    app.cb_ci_day.pack(side="left", padx=(2, 20))
    now = datetime.now()
    app.cb_ci_year.set(str(now.year))
    app.cb_ci_month.set(f"{now.month:02d}")
    app.cb_ci_day.set(f"{now.day:02d}")

    tomorrow = now + timedelta(days=1)
    ctk.CTkLabel(date_frame_combined, text="Çıkış:", font=app.font_normal).pack(side="left", padx=(20, 5))
    app.cb_co_year = ctk.CTkComboBox(date_frame_combined, width=70, values=years, state="readonly", font=app.font_normal)
    app.cb_co_year.pack(side="left", padx=2)
    app.cb_co_month = ctk.CTkComboBox(date_frame_combined, width=55, values=months, state="readonly", font=app.font_normal)
    app.cb_co_month.pack(side="left", padx=2)
    app.cb_co_day = ctk.CTkComboBox(date_frame_combined, width=55, values=days, state="readonly", font=app.font_normal)
    app.cb_co_day.pack(side="left", padx=2)
    app.cb_co_year.set(str(tomorrow.year))
    app.cb_co_month.set(f"{tomorrow.month:02d}")
    app.cb_co_day.set(f"{tomorrow.day:02d}")

    row_index += 1

    lbl_price = ctk.CTkLabel(form_card, text="Gecelik Ücret:", font=app.font_normal, text_color="#111827")
    lbl_price.grid(row=row_index, column=0, padx=(15, 5), pady=8, sticky="w")
    app.entry_res_price = ctk.CTkEntry(form_card, width=150, font=app.font_normal, placeholder_text="0.00", fg_color="#f5f5f5")
    app.entry_res_price.grid(row=row_index, column=1, padx=(0, 15), pady=8, sticky="w")

    lbl_guest_count = ctk.CTkLabel(form_card, text="Kişi Sayısı:", font=app.font_normal, text_color="#111827")
    lbl_guest_count.grid(row=row_index, column=2, padx=(15, 5), pady=8, sticky="w")
    app.combo_guest_count = ctk.CTkComboBox(
        form_card,
        width=120,
        font=app.font_normal,
        values=["1"],
        state="readonly",
        command=lambda val: on_guest_count_change(app, val),
    )
    app.combo_guest_count.grid(row=row_index, column=3, padx=(0, 15), pady=8, sticky="w")
    app.combo_guest_count.set("1")

    # Message row
    row_index += 1
    app.label_res_message = ctk.CTkLabel(form_card, text="", font=("Poppins", 11), text_color="#dc2626")
    app.label_res_message.grid(row=row_index, column=0, columnspan=4, padx=15, pady=(4, 4), sticky="w")

    btn_save_res = ctk.CTkButton(
        form_card,
        text="Rezervasyonu Tamamla",
        font=app.font_normal,
        fg_color=app.color_accent,
        hover_color=app.color_accent_alt,
        text_color="white",
        command=app.save_reservation
    )
    btn_save_res.grid(row=row_index, column=5, columnspan=1, padx=(15, 15), pady=8, sticky="e")
    app.btn_save_res = btn_save_res
    row_index += 1

    # Filters and list
    app.res_filter_state = "active"
    filter_frame = ctk.CTkFrame(frame, fg_color="transparent")
    filter_frame.pack(fill="x", padx=20, pady=(0, 6))

    def update_filter_styles(selected):
        buttons = {
            "active": app.btn_filter_active,
            "checked_out": app.btn_filter_checked_out,
            "cancelled": app.btn_filter_cancelled,
        }
        for key, btn in buttons.items():
            if not btn:
                continue
            if key == selected:
                btn.configure(fg_color=app.color_accent, text_color="white", hover_color=app.color_accent_alt)
            else:
                btn.configure(fg_color="#e5e7eb", text_color="#111827", hover_color="#d1d5db")

    def set_filter(filter_key: str):
        app.res_filter_state = filter_key
        update_filter_styles(filter_key)
        app.build_reservations_list()

    app.btn_filter_active = ctk.CTkButton(
        filter_frame,
        text="Mevcut",
        width=120,
        font=("Poppins", 11, "bold"),
        corner_radius=10,
        fg_color=app.color_accent,
        hover_color=app.color_accent_alt,
        text_color="white",
        command=lambda: set_filter("active")
    )
    app.btn_filter_active.pack(side="left", padx=(0, 6), pady=4)

    app.btn_filter_checked_out = ctk.CTkButton(
        filter_frame,
        text="Cikis Yapanlar",
        width=140,
        font=("Poppins", 11, "bold"),
        corner_radius=10,
        fg_color="#e5e7eb",
        hover_color="#d1d5db",
        text_color="#111827",
        command=lambda: set_filter("checked_out")
    )
    app.btn_filter_checked_out.pack(side="left", padx=6, pady=4)

    app.btn_filter_cancelled = ctk.CTkButton(
        filter_frame,
        text="Iptal Edilenler",
        width=140,
        font=("Poppins", 11, "bold"),
        corner_radius=10,
        fg_color="#e5e7eb",
        hover_color="#d1d5db",
        text_color="#111827",
        command=lambda: set_filter("cancelled")
    )
    app.btn_filter_cancelled.pack(side="left", padx=6, pady=4)

    update_filter_styles(app.res_filter_state)

    app.reservations_scroll = ctk.CTkScrollableFrame(
        frame,
        corner_radius=12,
        width=900,
        height=320,
        fg_color=app.color_panel
    )
    app.reservations_scroll.pack(fill="both", expand=True, padx=20, pady=(2, 12))

    app.label_total_revenue = ctk.CTkLabel(
        frame,
        text="Toplam Odeme: 0 TL",
        font=("Poppins", 12, "bold"),
        text_color=app.color_text_main,
        fg_color="transparent"
    )
    app.label_total_revenue.pack(anchor="e", padx=30, pady=(0, 10))

    app.build_reservations_list()
    app.refresh_reservation_choices()
    return frame


def refresh_reservation_choices(app):
    """Misafir ve Oda ComboBox'larını günceller."""
    app.guest_choice_map = getattr(app, "guest_choice_map", {})
    app.guest_id_to_label = getattr(app, "guest_id_to_label", {})

    # Mevcut seçimleri koru ki dolu misafirler de listede kalsın (düzenleme modu)
    existing_labels = [cb.get() for cb in getattr(app, "guest_selectors", [])] if hasattr(app, "guest_selectors") else []

    guests = db.get_guests_without_reservation()
    guest_display_list = []

    for gid, first_name, last_name in guests:
        label = f"{first_name} {last_name}"
        guest_display_list.append(label)
        app.guest_choice_map[label] = gid
        app.guest_id_to_label[gid] = label

    # Düzenlenen rezervasyondaki misafirleri de seçeneklere ekle
    for lbl in existing_labels:
        if lbl not in guest_display_list:
            guest_display_list.append(lbl)
        # label -> id eşleşmesi yoksa oluşturmaya çalış
        if lbl not in app.guest_choice_map:
            for gid, name in app.guest_id_to_label.items():
                if name == lbl:
                    app.guest_choice_map[lbl] = gid
                    break

    if guest_display_list:
        app.guest_selector_values = guest_display_list
    else:
        app.guest_selector_values = ["Misafir yok"]

    rebuild_guest_selectors(app, max(1, len(existing_labels)), preset_labels=existing_labels)

    app.room_choice_map = {}
    rooms = db.get_free_rooms()
    room_display_list = []
    for rid, room_no, room_type in rooms:
        label = f"#{room_no} ({room_type})"
        room_display_list.append(label)
        app.room_choice_map[label] = rid

    if room_display_list:
        app.combo_res_room.configure(values=room_display_list)
        app.combo_res_room.set(room_display_list[0])
        app.on_room_change(room_display_list[0])
    else:
        app.combo_res_room.configure(values=["Bos oda yok"])
        app.combo_res_room.set("Bos oda yok")
        app.entry_res_price.delete(0, "end")
        if hasattr(app, "combo_guest_count"):
            app.combo_guest_count.configure(values=["1"])
            app.combo_guest_count.set("1")


def on_room_change(app, selected_label: str):
    """Oda seçimi değiştiğinde fiyatı ve kapasiteyi günceller."""
    room_id = app.room_choice_map.get(selected_label)
    if not room_id:
        app.entry_res_price.delete(0, "end")
        return

    price = db.get_nightly_price_for_room(room_id)
    if price is not None:
        app.entry_res_price.delete(0, "end")
        app.entry_res_price.insert(0, str(price))

    capacity = db.get_room_capacity(room_id)
    cap_val = capacity if capacity and capacity > 0 else 1
    options = [str(i) for i in range(1, cap_val + 1)]
    if hasattr(app, "combo_guest_count"):
        current_val = app.combo_guest_count.get()
        app.combo_guest_count.configure(values=options)
        if current_val not in options:
            app.combo_guest_count.set(options[-1])
        on_guest_count_change(app, app.combo_guest_count.get())


def get_status_tag_colors(status: str):
    status_upper = status.upper()
    if status_upper == 'CANCELLED':
        return {"color": "#fecaca", "text_color": "#991b1b", "text": "IPTAL EDILDI"}
    elif status_upper == 'CONFIRMED':
        return {"color": "#bfdbfe", "text_color": "#1e40af", "text": "ONAYLANDI"}
    elif status_upper == 'CHECKED_IN':
        return {"color": "#fcd34d", "text_color": "#92400e", "text": "GIRIS YAPTI"}
    elif status_upper == 'CHECKED_OUT':
        return {"color": "#a7f3d0", "text_color": "#065f46", "text": "CIKIS YAPTI"}
    else:
        return {"color": "#e5e7eb", "text_color": "#374151", "text": status_upper}


def build_reservations_list(app):
    for child in app.reservations_scroll.winfo_children():
        child.destroy()

    reservations = db.get_all_reservations()
    if not reservations:
        lbl = ctk.CTkLabel(
            app.reservations_scroll,
            text="Henuz rezervasyon kaydi yok.",
            font=app.font_normal,
            text_color=app.color_text_main
        )
        lbl.pack(pady=40)
        app.label_total_revenue.configure(text="Toplam Odeme: 0 TL")
        return

    # ID sütununu kaldırdık: sıra no + Misafir + Oda + tarih vs.
    cols = ["#", "Misafir", "Oda", "Giris", "Cikis", "Tutar", "Durum", "Islemler"]
    # Genişlikleri düzenledik: daha dar durum, daha geniş işlemler
    widths = [40, 230, 80, 105, 105, 110, 90, 250]
    padding = 8

    active = [r for r in reservations if (r[7] or "").upper() not in ("CANCELLED", "CHECKED_OUT")]
    checked_out = [r for r in reservations if (r[7] or "").upper() == "CHECKED_OUT"]
    cancelled = [r for r in reservations if (r[7] or "").upper() == "CANCELLED"]

    selected = getattr(app, "res_filter_state", "active")
    if selected == "checked_out":
        dataset = checked_out
        header_title = "Cikis Yapanlar"
    elif selected == "cancelled":
        dataset = cancelled
        header_title = "Iptal Edilenler"
    else:
        dataset = active
        header_title = "Mevcut Rezervasyonlar"
        selected = "active"

    # Tarihe (check-in) göre, sonra ID'ye göre sırala
    dataset = sorted(dataset, key=lambda r: (r[5], r[0]))

    def add_header(container, title):
        title_lbl = ctk.CTkLabel(
            container,
            text=title,
            font=("Poppins", 13, "bold"),
            text_color=app.color_text_main
        )
        title_lbl.pack(fill="x", padx=12, pady=(8, 2))

        header = ctk.CTkFrame(container, fg_color=app.color_sidebar_light, corner_radius=8)
        header.pack(fill="x", padx=12, pady=(2, 8))

        for i, (col, w) in enumerate(zip(cols, widths)):
            lbl = ctk.CTkLabel(
                header,
                text=col,
                font=("Poppins", 11, "bold"),
                text_color="#111827",
                width=w,
                anchor="w"
            )
            sticky_val = "e" if col in ["Tutar", "Durum", "Islemler"] else "w"
            lbl.grid(row=0, column=i, padx=padding, pady=4, sticky=sticky_val)
            header.grid_columnconfigure(i, weight=1 if i == 1 else 0)

    def add_row(container, res_index, res, row_state="active"):
        (
            res_id,
            primary_guest_id,
            room_id,
            guest_names_str,
            room_number,
            ci,
            co,
            status,
            total_amount,
            nightly_price,
            guest_count,
            guest_ids,
            guest_name_list,
        ) = res
        # Misafirleri ID'leriyle birlikte göster
        guest_display = "-"
        if guest_name_list and guest_ids and len(guest_name_list) == len(guest_ids):
            pairs = []
            for name, gid in zip(guest_name_list, guest_ids):
                pairs.append(f"{name} (ID:{gid})")
            guest_display = ", ".join(pairs)
        else:
            guest_display = guest_names_str or ", ".join(guest_name_list or []) or "-"
        is_cancelled = row_state == "cancelled"
        is_checked_out = row_state == "checked_out"
        status_to_show = "CANCELLED" if is_cancelled else status

        row_frame = ctk.CTkFrame(
            container,
            fg_color="#f3f4f6" if is_cancelled else app.color_card,
            corner_radius=8,
            border_color="#e5e7eb",
            border_width=1,
            height=48
        )
        row_frame.pack(fill="x", padx=12, pady=6)
        row_frame.pack_propagate(False)
        for i in range(len(cols)):
            row_frame.grid_columnconfigure(i, weight=0)

        # Misafirleri alt alta göstermek için \n ile ayrıştır
        guest_multiline = "\n".join(guest_display.split(", "))
        data_values = [
            str(res_index),
            guest_multiline,
            f"#{room_number}",
            ci.strftime("%Y-%m-%d"),
            co.strftime("%Y-%m-%d"),
            f"{float(total_amount):.2f} TL" if total_amount is not None else "0.00 TL",
            "",
            ""
        ]

        for i, val in enumerate(data_values):
            col_name = cols[i]
            if col_name in ["Durum", "Islemler"]:
                continue
            if col_name == "Misafir":
                lbl = ctk.CTkLabel(
                    row_frame,
                    text=val,
                    font=("Poppins", 11, "bold"),
                    text_color="#1890ff" if not is_cancelled else "#9ca3af",
                    width=widths[i],
                    anchor="w",
                    cursor="hand2",
                    justify="left",
                )
                lbl.bind("<Button-1>", lambda event, rid=res_id: app.open_reservation_expenses(rid))
                sticky_val = "w"
            else:
                lbl = ctk.CTkLabel(
                    row_frame,
                    text=val,
                    font=app.font_normal,
                    text_color=app.color_text_main if not is_cancelled else "#9ca3af",
                    width=widths[i],
                    anchor="w"
                )
                sticky_val = "e" if col_name == "Tutar" else "w"
            lbl.grid(row=0, column=i, padx=padding, pady=4, sticky=sticky_val)

        status_info = get_status_tag_colors(status_to_show or "")
        status_lbl = ctk.CTkLabel(
            row_frame,
            text=status_info["text"],
            font=("Poppins", 10, "bold"),
            fg_color=status_info["color"],
            text_color=status_info["text_color"],
            corner_radius=6,
            width=widths[6]
        )
        status_lbl.grid(row=0, column=6, padx=padding, pady=4, sticky="w")

        action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        action_frame.grid(row=0, column=7, padx=padding, pady=4, sticky="e")

        btn_expenses = ctk.CTkButton(
            action_frame,
            text="Harcamalar",
            width=90,
            font=("Poppins", 10, "bold"),
            fg_color="#e0f2fe",
            hover_color="#bfdbfe",
            text_color="#0f172a",
            command=lambda rid=res_id: app.open_reservation_expenses(rid)
        )
        btn_expenses.pack(side="left", padx=4, pady=2)

        if is_cancelled:
            btn_restore = ctk.CTkButton(
                action_frame,
                text="Aktif Et",
                width=80,
                font=("Poppins", 10, "bold"),
                fg_color="#bfdbfe",
                hover_color="#93c5fd",
                text_color="#0f172a",
                command=lambda rid=res_id: app.reactivate_reservation(rid)
            )
            btn_restore.pack(side="left", padx=4, pady=2)
        elif is_checked_out:
            btn_undo = ctk.CTkButton(
                action_frame,
                text="Aktif Et",
                width=80,
                font=("Poppins", 10, "bold"),
                fg_color="#bfdbfe",
                hover_color="#93c5fd",
                text_color="#0f172a",
                command=lambda rid=res_id: app.undo_checkout(rid)
            )
            btn_undo.pack(side="left", padx=4, pady=2)
        else:
            button_width = 80
            upper_status = (status or "").upper()
            btn_edit = ctk.CTkButton(
                action_frame,
                text="Duzenle",
                width=70,
                font=("Poppins", 10, "bold"),
                fg_color="#cbd5e1",
                hover_color="#94a3b8",
                text_color="#0f172a",
                command=lambda res_tuple=res: app.start_edit_reservation(res_tuple)
            )
            btn_edit.pack(side="left", padx=4, pady=2)
            if upper_status == "CONFIRMED":
                btn_ci = ctk.CTkButton(
                    action_frame,
                    text="Giris Yap",
                    width=button_width,
                    font=("Poppins", 10, "bold"),
                    fg_color="#27ae60",
                    hover_color="#2ecc71",
                    text_color="white",
                    command=lambda rid=res_id: app.handleCheckIn(rid)
                )
                btn_ci.pack(side="left", padx=4, pady=2)
            elif upper_status == "CHECKED_IN":
                btn_co = ctk.CTkButton(
                    action_frame,
                    text="Cikis Yap",
                    width=button_width,
                    font=("Poppins", 10, "bold"),
                    fg_color="#e67e22",
                    hover_color="#f39c12",
                    text_color="white",
                    command=lambda rid=res_id: app.handleCheckOut(rid)
                )
                btn_co.pack(side="left", padx=4, pady=2)

            if upper_status in ["CONFIRMED", "CHECKED_IN"]:
                btn_cancel = ctk.CTkButton(
                    action_frame,
                    text="Iptal",
                    width=70,
                    font=("Poppins", 10, "bold"),
                    fg_color="#c0392b",
                    hover_color="#e74c3c",
                    text_color="white",
                    command=lambda rid=res_id: app.cancel_reservation(rid)
                )
                btn_cancel.pack(side="left", padx=4, pady=2)

    if dataset:
        add_header(app.reservations_scroll, header_title)
        total_sum = 0.0
        for idx, r in enumerate(dataset, start=1):
            add_row(app.reservations_scroll, idx, r, row_state=selected)
            if r[8] is not None:
                total_sum += float(r[8])
        app.label_total_revenue.configure(text=f"Toplam Odeme: {total_sum:.2f} TL")
    else:
        lbl = ctk.CTkLabel(
            app.reservations_scroll,
            text="Bu kategoride rezervasyon yok.",
            font=app.font_normal,
            text_color=app.color_text_main
        )
        lbl.pack(pady=30)
        app.label_total_revenue.configure(text="Toplam Odeme: 0 TL")


def start_edit_reservation(app, res_tuple):
    (
        res_id,
        primary_guest_id,
        room_id,
        guest_names_str,
        room_number,
        ci,
        co,
        status,
        total_amount,
        nightly_price,
        guest_count,
        guest_ids,
        guest_name_list,
    ) = res_tuple

    # Hazir map'ler yoksa olustur
    if not hasattr(app, "guest_choice_map"):
        app.guest_choice_map = {}
    if not hasattr(app, "guest_id_to_label"):
        app.guest_id_to_label = {}

    app.editing_reservation_id = res_id
    app.editing_reservation_status = status

    room_label = f"#{room_number}"
    current_room_values = list(app.combo_res_room.cget("values"))
    app.room_choice_map[room_label] = room_id
    if room_label not in current_room_values:
        app.combo_res_room.configure(values=current_room_values + [room_label])
    app.combo_res_room.set(room_label)
    app.on_room_change(room_label)

    # Misafir listesi ve ID'leri map'le
    labels = []
    if guest_ids and guest_name_list and len(guest_ids) == len(guest_name_list):
        for gid, lbl in zip(guest_ids, guest_name_list):
            if lbl:
                labels.append(lbl)
                app.guest_choice_map[lbl] = gid
                app.guest_id_to_label[gid] = lbl
    else:
        for gid in guest_ids or []:
            lbl = app.guest_id_to_label.get(gid)
            if lbl:
                labels.append(lbl)
                app.guest_choice_map[lbl] = gid
    if not labels and guest_names_str:
        labels = guest_names_str.split(", ")

    # Seçenek listesine olmayan etiketleri ekle
    extra_vals = [l for l in labels if l not in getattr(app, "guest_selector_values", [])]
    if extra_vals:
        app.guest_selector_values = list(app.guest_selector_values) + extra_vals if hasattr(app, "guest_selector_values") else extra_vals
    app.combo_guest_count.set(str(max(1, len(labels))))
    rebuild_guest_selectors(app, max(1, len(labels)), preset_labels=labels)

    app.cb_ci_year.set(f"{ci.year}")
    app.cb_ci_month.set(f"{ci.month:02d}")
    app.cb_ci_day.set(f"{ci.day:02d}")
    app.cb_co_year.set(f"{co.year}")
    app.cb_co_month.set(f"{co.month:02d}")
    app.cb_co_day.set(f"{co.day:02d}")

    app.entry_res_price.delete(0, "end")
    app.entry_res_price.insert(0, str(nightly_price or ""))

    if hasattr(app, "btn_save_res"):
        app.btn_save_res.configure(text="Rezervasyonu Guncelle")

    app.label_res_message.configure(
        text=f"Düzenleme modunda: ID {res_id}",
        text_color="#0ea5e9"
    )


def save_reservation(app):
    guest_labels = [cb.get() for cb in getattr(app, "guest_selectors", [])] if hasattr(app, "guest_selectors") else []
    guest_ids = []
    for lbl in guest_labels:
        gid = app.guest_choice_map.get(lbl)
        if gid:
            guest_ids.append(gid)

    room_label = app.combo_res_room.get() if hasattr(app, "combo_res_room") else ""
    if not guest_ids:
        app.label_res_message.configure(text="Önce misafir seçmelisiniz.", text_color="#dc2626")
        return
    if room_label == "Bos oda yok" or not room_label:
        app.label_res_message.configure(text="Müsait oda bulunamadı.", text_color="#dc2626")
        return

    guest_id_primary = guest_ids[0]
    room_id = app.room_choice_map.get(room_label)

    try:
        ci_year = int(app.cb_ci_year.get())
        ci_month = int(app.cb_ci_month.get())
        ci_day = int(app.cb_ci_day.get())
        co_year = int(app.cb_co_year.get())
        co_month = int(app.cb_co_month.get())
        co_day = int(app.cb_co_day.get())
        check_in_date = date(ci_year, ci_month, ci_day)
        check_out_date = date(co_year, co_month, co_day)
    except Exception:
        app.label_res_message.configure(text="Tarih formatı hatalı.", text_color="#dc2626")
        return

    if check_out_date <= check_in_date:
        app.label_res_message.configure(text="Çıkış tarihi, giriş tarihinden sonra olmalı.", text_color="#dc2626")
        return

    if check_in_date < date.today():
        app.label_res_message.configure(text="Giriş tarihi geçmiş bir gün olamaz.", text_color="#dc2626")
        return

    price_str = app.entry_res_price.get().strip()
    try:
        nightly_price = float(price_str)
    except ValueError:
        app.label_res_message.configure(text="Gecelik ücret geçerli bir sayı olmalı.", text_color="#dc2626")
        return

    guest_count = len(guest_ids)
    if guest_count <= 0:
        app.label_res_message.configure(text="Kişi sayısı en az 1 olmalı.", text_color="#dc2626")
        return

    capacity = db.get_room_capacity(room_id)
    if capacity is not None and guest_count > capacity:
        app.label_res_message.configure(
            text=f"Bu oda en fazla {capacity} kişi alır.",
            text_color="#dc2626"
        )
        return

    exclude_id = getattr(app, "editing_reservation_id", None)
    if db.room_has_conflict(
        room_id,
        check_in_date,
        check_out_date,
        exclude_reservation_id=exclude_id,
        requested_guest_count=guest_count,
    ):
        app.label_res_message.configure(text="Seçilen tarihlerde bu oda kapasitesi dolu.", text_color="#dc2626")
        return

    if exclude_id:
        ok = db.update_reservation(
            exclude_id,
            guest_id_primary,
            room_id,
            check_in_date,
            check_out_date,
            nightly_price,
            guest_ids=guest_ids,
            status=getattr(app, "editing_reservation_status", "CONFIRMED"),
        )
        if not ok:
            app.label_res_message.configure(text="Rezervasyon güncellenirken hata oluştu.", text_color="#dc2626")
            return
        app.label_res_message.configure(text=f"Rezervasyon güncellendi (ID: {exclude_id}).", text_color="#16a34a")
        reset_edit_mode(app)
    else:
        new_id = db.insert_reservation(
            guest_id_primary,
            room_id,
            check_in_date,
            check_out_date,
            nightly_price,
            guest_ids=guest_ids,
        )
        if new_id is None:
            app.label_res_message.configure(text="Rezervasyon eklenirken hata oluştu.", text_color="#dc2626")
            return
        app.label_res_message.configure(text=f"Rezervasyon oluşturuldu (ID: {new_id})", text_color="#16a34a")

    app.build_reservations_list()
    app.refresh_reservation_choices()
    app.build_room_cards()
    app.refresh_dashboard()


def cancel_reservation(app, reservation_id: int):
    ok = db.update_reservation_status(reservation_id, "CANCELLED")
    if ok:
        app.label_res_message.configure(
            text=f"Rezervasyon iptal edildi (ID: {reservation_id}).",
            text_color="#16a34a"
        )
        app.build_reservations_list()
        app.refresh_reservation_choices()
        app.build_room_cards()
        app.refresh_dashboard()
    else:
        app.label_res_message.configure(
            text="Rezervasyon iptal edilirken hata oluştu.",
            text_color="#dc2626"
        )


def reactivate_reservation(app, reservation_id: int):
    ok = db.update_reservation_status(reservation_id, "CONFIRMED")
    if ok:
        app.label_res_message.configure(
            text=f"Rezervasyon yeniden aktif edildi (ID: {reservation_id}).",
            text_color="#16a34a"
        )
        app.build_reservations_list()
        app.refresh_reservation_choices()
        app.build_room_cards()
        app.refresh_dashboard()
    else:
        app.label_res_message.configure(
            text="Rezervasyon yeniden aktif edilirken hata olustu.",
            text_color="#dc2626"
        )


def reset_edit_mode(app):
    app.editing_reservation_id = None
    app.editing_reservation_status = None
    if hasattr(app, "btn_save_res"):
        app.btn_save_res.configure(text="Rezervasyonu Tamamla")
    if hasattr(app, "combo_guest_count"):
        app.combo_guest_count.set("1")
    rebuild_guest_selectors(app, 1)


def open_reservation_expenses(app, reservation_id: int):
    """Rezervasyon harcama/pansiyon detaylarini modalda gosterir (konaklama + ek harcamalar)."""
    # Eski popup'u kapat
    try:
        if getattr(app, "expenses_popup", None) is not None:
            app.expenses_popup.destroy()
            app.expenses_popup = None
    except Exception:
        pass

    try:
        data = db.get_reservation_pricing(reservation_id)
        charges = db.get_reservation_charges(reservation_id)
        services = db.get_services()
        if not data:
            raise ValueError("Rezervasyon detaylari getirilemedi.")

        res_id, guest_names, room_number, ci, co, nightly_price, guest_count, total_amount = data
        guest_names = guest_names or "-"
        guest_count = guest_count or 1
        nights = (co - ci).days if ci and co else 0
        nightly_price_f = float(nightly_price or 0)
        lodging_total = nightly_price_f * max(nights, 0) * guest_count
        extras_total = 0.0
        for row in charges or []:
            # row: id, service_id, name, category, qty, price, line_total, created_at
            try:
                extras_total += float(row[6] or 0)
            except Exception:
                extras_total += float(row[5] or 0)
        display_total = float(total_amount) if total_amount is not None else lodging_total
        grand_total = lodging_total + extras_total

        modal = ctk.CTkToplevel(app)
        modal.title(f"Rezervasyon Harcamalari (ID: {res_id})")
        modal.geometry("780x520")
        modal.transient(app)
        modal.grab_set()
        modal.focus_force()
        app.expenses_popup = modal

        container = ctk.CTkFrame(modal, corner_radius=12, fg_color=app.color_card)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 0))
        ctk.CTkLabel(
            header_frame,
            text="Faturaya Harcama Ekle",
            font=("Poppins", 16, "bold"),
            text_color=app.color_text_main
        ).pack(anchor="w")
        ctk.CTkLabel(
            header_frame,
            text=f"Rezervasyon: #{res_id} (Oda #{room_number})",
            font=app.font_subtitle,
            text_color="#4b5563"
        ).pack(anchor="w", pady=(0, 6))

        info_frame = ctk.CTkFrame(container, fg_color=app.color_panel, corner_radius=10)
        info_frame.pack(fill="x", padx=12, pady=(4, 10))
        ctk.CTkLabel(info_frame, text="Misafir:", font=app.font_normal, text_color="#0f172a").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        ctk.CTkLabel(info_frame, text=guest_names, font=("Poppins", 12, "bold"), text_color=app.color_text_main).grid(row=0, column=1, padx=10, pady=8, sticky="w")
        ctk.CTkLabel(info_frame, text="Tarih:", font=app.font_normal, text_color="#0f172a").grid(row=1, column=0, padx=10, pady=8, sticky="w")
        ctk.CTkLabel(
            info_frame,
            text=f"Giris {ci.strftime('%Y-%m-%d')} • Cikis {co.strftime('%Y-%m-%d')} • Gece {nights} • Kisi {guest_count}",
            font=app.font_normal,
            text_color="#4b5563"
        ).grid(row=1, column=1, padx=10, pady=8, sticky="w")

        # Hizmet ekleme formu (webdeki modal gibi üstte, sade)
        form_card = ctk.CTkFrame(container, fg_color=app.color_panel, corner_radius=10)
        form_card.pack(fill="x", padx=12, pady=(4, 10))

        form_card.columnconfigure(1, weight=1)

        ctk.CTkLabel(
            form_card,
            text="Hizmet Adi",
            font=app.font_normal,
            text_color="#0f172a"
        ).grid(row=0, column=0, padx=10, pady=(10, 4), sticky="w")

        service_labels = []
        service_map = {}
        for sid, name, category, price in services:
            label = f"{name} ({category or '-'} - {float(price or 0):.2f} TL)"
            service_labels.append(label)
            service_map[label] = (sid, price)

        service_cb = ctk.CTkComboBox(
            form_card,
            width=320,
            font=app.font_normal,
            values=service_labels or ["Hizmet yok"],
            state="readonly"
        )
        if service_labels:
            service_cb.set(service_labels[0])
        else:
            service_cb.set("Hizmet yok")
        service_cb.grid(row=0, column=1, padx=10, pady=(10, 4), sticky="ew")

        ctk.CTkLabel(form_card, text="Adet", font=app.font_normal, text_color="#0f172a").grid(row=1, column=0, padx=10, pady=4, sticky="w")
        qty_entry = ctk.CTkEntry(form_card, width=80, font=app.font_normal)
        qty_entry.insert(0, "1")
        qty_entry.grid(row=1, column=1, padx=10, pady=4, sticky="w")

        msg_label = ctk.CTkLabel(form_card, text="", font=("Poppins", 10), text_color="#dc2626")
        msg_label.grid(row=2, column=0, columnspan=2, padx=10, pady=(2, 6), sticky="w")

        def add_charge():
            selected = service_cb.get()
            if selected not in service_map:
                msg_label.configure(text="Hizmet seÇõn.", text_color="#dc2626")
                return
            try:
                qty_val = int(qty_entry.get().strip() or "1")
                if qty_val <= 0:
                    raise ValueError
            except Exception:
                msg_label.configure(text="Adet 1 veya daha bÇôyÇôk olmali.", text_color="#dc2626")
                return
            service_id, _price = service_map[selected]
            ok = db.add_reservation_charge(res_id, service_id, qty_val)
            if ok:
                msg_label.configure(text="Harcama eklendi.", text_color="#16a34a")
                qty_entry.delete(0, "end")
                qty_entry.insert(0, "1")
                render_charges()
            else:
                msg_label.configure(text="Harcama eklenemedi.", text_color="#dc2626")

        add_btn = ctk.CTkButton(
            form_card,
            text="Harcama Ekle",
            width=140,
            fg_color=app.color_accent if service_labels else "#d1d5db",
            hover_color=app.color_accent_alt if service_labels else "#d1d5db",
            text_color="white",
            command=add_charge if service_labels else None
        )
        add_btn.grid(row=0, column=2, rowspan=2, padx=10, pady=8, sticky="e")
        if not service_labels:
            msg_label.configure(text="Hizmet tanimi bulunamadı. Önce services tablosuna kayit ekleyin.", text_color="#dc2626")

        breakdown = ctk.CTkFrame(container, fg_color="#f8fafc", corner_radius=10)
        breakdown.pack(fill="x", padx=16, pady=(2, 10))

        ctk.CTkLabel(
            breakdown,
            text=f"Konaklama: {nightly_price_f:.2f} TL x {max(nights,0)} gece x {guest_count} kisi = {lodging_total:.2f} TL",
            font=app.font_normal,
            text_color="#0f172a"
        ).pack(anchor="w", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            breakdown,
            text=f"Ek Harcamalar: {extras_total:.2f} TL",
            font=app.font_normal,
            text_color="#0f172a"
        ).pack(anchor="w", padx=12, pady=(0, 4))

        lbl_grand = ctk.CTkLabel(
            breakdown,
            text=f"Toplam (konaklama + ek): {grand_total:.2f} TL",
            font=("Poppins", 13, "bold"),
            text_color="#0f172a"
        )
        lbl_grand.pack(anchor="w", padx=12, pady=(0, 4))

        if total_amount is not None and abs(display_total - lodging_total) > 0.01:
            ctk.CTkLabel(
                breakdown,
                text=f"Kayitli toplam: {display_total:.2f} TL",
                font=("Poppins", 11),
                text_color="#6b7280"
            ).pack(anchor="w", padx=12, pady=(0, 10))

        # Ek harcamalar tablosu
        charges_card = ctk.CTkFrame(container, fg_color=app.color_panel, corner_radius=10)
        charges_card.pack(fill="both", expand=True, padx=16, pady=(6, 12))

        header_row = ctk.CTkFrame(charges_card, fg_color="#e5e7eb", corner_radius=8)
        header_row.pack(fill="x", padx=8, pady=(8, 4))
        headers = ["Hizmet", "Kategori", "Adet", "Birim", "Tutar", "Tarih"]
        widths = [200, 140, 60, 80, 90, 140]
        for i, (h, w) in enumerate(zip(headers, widths)):
            lbl = ctk.CTkLabel(header_row, text=h, width=w, font=("Poppins", 10, "bold"), text_color="#0f172a", anchor="w")
            lbl.grid(row=0, column=i, padx=6, pady=6, sticky="w")

        list_frame = ctk.CTkScrollableFrame(charges_card, fg_color="transparent", height=220, corner_radius=8)
        list_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        def open_edit_modal(folio_id, current_service_id, current_qty, current_price):
            modal_edit = ctk.CTkToplevel(modal)
            modal_edit.title("Harcama Düzenle")
            modal_edit.geometry("420x260")
            modal_edit.transient(modal)
            modal_edit.grab_set()

            # Hizmet secimi
            edit_service_cb = ctk.CTkComboBox(
                modal_edit,
                width=260,
                font=app.font_normal,
                values=service_labels or ["Hizmet yok"],
                state="readonly"
            )
            default_label = None
            for lbl, (sid, _) in service_map.items():
                if sid == current_service_id:
                    default_label = lbl
                    break
            if default_label:
                edit_service_cb.set(default_label)
            elif service_labels:
                edit_service_cb.set(service_labels[0])
            else:
                edit_service_cb.set("Hizmet yok")
            edit_service_cb.pack(padx=16, pady=(16, 6), anchor="w")

            qty_edit = ctk.CTkEntry(modal_edit, width=80, font=app.font_normal)
            qty_edit.insert(0, str(current_qty or 1))
            qty_edit.pack(padx=16, pady=6, anchor="w")

            msg_edit = ctk.CTkLabel(modal_edit, text="", font=("Poppins", 10), text_color="#dc2626")
            msg_edit.pack(padx=16, pady=(2, 6), anchor="w")

            def save_edit():
                selected_lbl = edit_service_cb.get()
                if selected_lbl not in service_map:
                    msg_edit.configure(text="Hizmet seÇõn.", text_color="#dc2626")
                    return
                try:
                    qv = int(qty_edit.get().strip() or "1")
                    if qv <= 0:
                        raise ValueError
                except Exception:
                    msg_edit.configure(text="Adet 1 veya daha bÇôyÇôk olmali.", text_color="#dc2626")
                    return
                sid, _pr = service_map[selected_lbl]
                ok = db.update_reservation_charge(folio_id, res_id, sid, qv)
                if ok:
                    render_charges()
                    modal_edit.destroy()
                else:
                    msg_edit.configure(text="GÇ¬ncelleme hatasi.", text_color="#dc2626")

            def delete_charge():
                ok = db.delete_reservation_charge(folio_id, res_id)
                if ok:
                    render_charges()
                    modal_edit.destroy()
                else:
                    msg_edit.configure(text="Silme hatasi.", text_color="#dc2626")

            btn_frame = ctk.CTkFrame(modal_edit, fg_color="transparent")
            btn_frame.pack(padx=16, pady=10, anchor="e")
            ctk.CTkButton(btn_frame, text="Sil", fg_color="#ef4444", hover_color="#dc2626", text_color="white",
                          width=70, command=delete_charge).pack(side="left", padx=6)
            ctk.CTkButton(btn_frame, text="Kaydet", fg_color=app.color_accent, hover_color=app.color_accent_alt,
                          text_color="white", width=80, command=save_edit).pack(side="left", padx=6)

        def render_charges():
            for child in list_frame.winfo_children():
                child.destroy()
            current_charges = db.get_reservation_charges(res_id)
            current_extras = 0.0
            for row in current_charges or []:
                try:
                    current_extras += float(row[6] or 0)  # line_total
                except Exception:
                    current_extras += float(row[5] or 0)
            lbl_grand.configure(text=f"Toplam (konaklama + ek): {(lodging_total + current_extras):.2f} TL")
            if current_charges:
                for row in current_charges:
                    folio_id, svc_id, svc_name, category, qty, price, line_total, created_at = row
                    vals = [
                        svc_name or "-",
                        category or "-",
                        str(qty or 0),
                        f"{float(price or 0):.2f} TL",
                        f"{float(line_total or 0):.2f} TL",
                        created_at.strftime("%Y-%m-%d") if created_at else "-",
                    ]
                    item_row = ctk.CTkFrame(list_frame, fg_color=app.color_card, corner_radius=6, height=36)
                    item_row.pack(fill="x", padx=6, pady=2)
                    item_row.pack_propagate(False)
                    for i, (v, w) in enumerate(zip(vals, widths)):
                        lbl = ctk.CTkLabel(item_row, text=v, width=w, font=app.font_normal, text_color="#111827", anchor="w")
                        lbl.grid(row=0, column=i, padx=6, pady=6, sticky="w")
                    action_btn = ctk.CTkButton(
                        item_row,
                        text="Düzenle",
                        width=70,
                        font=("Poppins", 10),
                        fg_color="#d1d5db",
                        hover_color="#9ca3af",
                        text_color="#111827",
                        command=lambda fid=folio_id, sid=svc_id, q=qty, p=price: open_edit_modal(fid, sid, q, p)
                    )
                    action_btn.grid(row=0, column=len(vals), padx=6, pady=6, sticky="e")
            else:
                empty_lbl = ctk.CTkLabel(
                    list_frame,
                    text="Ek harcama kaydi yok.",
                    font=app.font_normal,
                    text_color="#6b7280"
                )
                empty_lbl.pack(fill="x", padx=10, pady=12)

        render_charges()

        # Harcama ekleme formu
        form_card = ctk.CTkFrame(container, fg_color=app.color_panel, corner_radius=10)
        form_card.pack(fill="x", padx=16, pady=(4, 10))

        ctk.CTkLabel(
            form_card,
            text="Hizmet Ekle",
            font=("Poppins", 12, "bold"),
            text_color=app.color_text_main
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=10, pady=(10, 4))

        service_labels = []
        service_map = {}
        for sid, name, category, price in services:
            label = f"{name} ({category or '-'} - {float(price or 0):.2f} TL)"
            service_labels.append(label)
            service_map[label] = (sid, price)
        service_cb = ctk.CTkComboBox(
            form_card,
            width=320,
            font=app.font_normal,
            values=service_labels or ["Hizmet yok"],
            state="readonly"
        )
        if service_labels:
            service_cb.set(service_labels[0])
        else:
            service_cb.set("Hizmet yok")
        service_cb.grid(row=1, column=0, columnspan=2, padx=10, pady=6, sticky="w")

        ctk.CTkLabel(form_card, text="Adet:", font=app.font_normal, text_color="#0f172a").grid(row=1, column=2, padx=6, pady=6, sticky="e")
        qty_entry = ctk.CTkEntry(form_card, width=60, font=app.font_normal)
        qty_entry.insert(0, "1")
        qty_entry.grid(row=1, column=3, padx=10, pady=6, sticky="w")
        qty_entry.bind("<KeyRelease>", lambda e: msg_label.configure(text=""))

        msg_label = ctk.CTkLabel(form_card, text="", font=("Poppins", 10), text_color="#dc2626")
        msg_label.grid(row=2, column=0, columnspan=4, padx=10, pady=(4, 6), sticky="w")

        def add_charge():
            selected = service_cb.get()
            if selected not in service_map:
                msg_label.configure(text="Hizmet seÇõn.", text_color="#dc2626")
                return
            try:
                qty_val = int(qty_entry.get().strip() or "1")
                if qty_val <= 0:
                    raise ValueError
            except Exception:
                msg_label.configure(text="Adet 1 veya daha bÇôyÇôk olmali.", text_color="#dc2626")
                return
            service_id, _price = service_map[selected]
            ok = db.add_reservation_charge(res_id, service_id, qty_val)
            if ok:
                msg_label.configure(text="Harcama eklendi.", text_color="#16a34a")
                qty_entry.delete(0, "end")
                qty_entry.insert(0, "1")
                render_charges()
            else:
                msg_label.configure(text="Harcama eklenemedi.", text_color="#dc2626")

        add_btn = ctk.CTkButton(
            form_card,
            text="Harcama Ekle",
            width=140,
            fg_color=app.color_accent if service_labels else "#d1d5db",
            hover_color=app.color_accent_alt if service_labels else "#d1d5db",
            text_color="white",
            command=add_charge if service_labels else None
        )
        add_btn.grid(row=3, column=3, padx=10, pady=(4, 10), sticky="e")
        if not service_labels:
            msg_label.configure(text="Hizmet tanimi bulunamadı. Önce services tablosuna kayit ekleyin.", text_color="#dc2626")

        btn_close = ctk.CTkButton(
            container,
            text="Kapat",
            width=100,
            fg_color="#e5e7eb",
            hover_color="#d1d5db",
            text_color="#111827",
            command=modal.destroy
        )
        btn_close.pack(anchor="e", padx=16, pady=(0, 8))

    except Exception as exc:
        err_modal = ctk.CTkToplevel(app)
        err_modal.title("Rezervasyon Harcamalari")
        err_modal.geometry("420x200")
        err_modal.transient(app)
        err_modal.grab_set()
        app.expenses_popup = err_modal
        ctk.CTkLabel(
            err_modal,
            text=f"Detaylar yuklenemedi:\n{exc}",
            font=app.font_normal,
            text_color="#b91c1c"
        ).pack(expand=True, fill="both", padx=18, pady=18)
