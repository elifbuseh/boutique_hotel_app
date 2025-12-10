# frontend/views/landing_view.py

import customtkinter as ctk
import tkinter.messagebox as mb
from datetime import date, datetime, timedelta 
from backend.services import hotel_service as db 

# KESİN DÜZELTME: create_landing_frame fonksiyonunun düzgün bir şekilde tanımlandığından emin olun.
def create_landing_frame(app, parent):
    """Müşteri arayüzünü (Landing View) oluşturur ve Ana Frame'i döndürür."""
    
    landing_frame = ctk.CTkFrame(parent, fg_color=app.color_bg, corner_radius=0)
    
    # 1. Admin Giriş Butonu
    admin_login_btn = ctk.CTkButton(
        landing_frame,
        text="Admin Girişi",
        command=lambda: open_login_modal(app), 
        fg_color=app.color_accent,
        text_color="white",
        font=app.font_normal,
        corner_radius=8,
        width=150
    )
    admin_login_btn.pack(side="top", anchor="ne", padx=30, pady=30)
    
    # 2. Ana Müşteri Arayüzü Başlık
    main_content = ctk.CTkFrame(landing_frame, fg_color="transparent")
    main_content.pack(expand=False, fill="x", pady=(10, 10)) 
    
    ctk.CTkLabel(
        main_content,
        text="BS OTEL REZERVASYON SİSTEMİ",
        font=("Poppins", 24, "bold"),
        text_color=app.color_text_main
    ).pack(pady=(0, 10))
    
    # --- İstatistik Kartları ---
    total_rooms = 0
    active_guests = 0
    occupancy_rate = 0.0
    
    try:
        stats_result = db.get_dashboard_stats()
        
        if isinstance(stats_result, tuple) and len(stats_result) >= 3:
            total_rooms = stats_result[0]
            active_guests = stats_result[1]
            occupancy_rate = stats_result[2]
        
    except Exception as e:
        print(f"Landing View İstatistik Çekme Hatası: {e}") 
        
    
    stats_frame = ctk.CTkFrame(landing_frame, fg_color="transparent")
    stats_frame.pack(fill="x", padx=40, pady=5) 
    stats_frame.columnconfigure((0, 1, 2), weight=1)
    
    # Kartlar kompakt tutuldu (height=80)
    _create_stat_card(stats_frame, 0, "🏠", "Toplam Oda", str(total_rooms), "#2ecc71", 80)
    _create_stat_card(stats_frame, 1, "👥", "Aktif Misafir", str(active_guests), "#9b59b6", 80)
    _create_stat_card(stats_frame, 2, "⭐", "Doluluk Oranı", f"{occupancy_rate:.0f}%", "#e74c3c", 80)
    
    ctk.CTkLabel(
        main_content,
        text="Müsait odaları ve fiyatları görmek için tarih seçin.",
        font=app.font_subtitle,
        text_color="#6b7280"
    ).pack(pady=(10, 10)) 

    # --- TARİH ARAMA FORMU ---
    search_card = ctk.CTkFrame(landing_frame, corner_radius=12, fg_color=app.color_card, border_color="#d1d5db", border_width=1)
    search_card.pack(fill="x", padx=40, pady=10)
    search_card.columnconfigure((0, 1), weight=1) 
    search_card.columnconfigure(2, weight=1) 

    current_year = datetime.now().year
    years = [str(y) for y in range(current_year, current_year + 3)]
    months = [f"{m:02d}" for m in range(1, 13)]
    days = [f"{d:02d}" for d in range(1, 32)]
    today = datetime.now()
    tomorrow = today + timedelta(days=1)
    
    # Giriş Tarihi Alanları
    ctk.CTkLabel(search_card, text="Giriş Tarihi:", font=app.font_normal).grid(row=0, column=0, padx=15, pady=10, sticky="w")
    frame_ci = ctk.CTkFrame(search_card, fg_color="transparent")
    frame_ci.grid(row=0, column=1, pady=10, sticky="ew")
    app.landing_ci_day = ctk.CTkComboBox(frame_ci, width=60, values=days, state="readonly")
    app.landing_ci_month = ctk.CTkComboBox(frame_ci, width=70, values=months, state="readonly")
    app.landing_ci_year = ctk.CTkComboBox(frame_ci, width=80, values=years, state="readonly")
    app.landing_ci_day.pack(side="left", padx=2); app.landing_ci_month.pack(side="left", padx=2); app.landing_ci_year.pack(side="left", padx=2)
    app.landing_ci_day.set(f"{today.day:02d}"); app.landing_ci_month.set(f"{today.month:02d}"); app.landing_ci_year.set(str(today.year))

    # Çıkış Tarihi Alanları
    ctk.CTkLabel(search_card, text="Çıkış Tarihi:", font=app.font_normal).grid(row=1, column=0, padx=15, pady=10, sticky="w")
    frame_co = ctk.CTkFrame(search_card, fg_color="transparent")
    frame_co.grid(row=1, column=1, pady=10, sticky="ew")
    app.landing_co_day = ctk.CTkComboBox(frame_co, width=60, values=days, state="readonly")
    app.landing_co_month = ctk.CTkComboBox(frame_co, width=70, values=months, state="readonly")
    app.landing_co_year = ctk.CTkComboBox(frame_co, width=80, values=years, state="readonly")
    app.landing_co_day.pack(side="left", padx=2); app.landing_co_month.pack(side="left", padx=2); app.landing_co_year.pack(side="left", padx=2)
    app.landing_co_day.set(f"{tomorrow.day:02d}"); app.landing_co_month.set(f"{tomorrow.month:02d}"); app.landing_co_year.set(str(tomorrow.year))

    # Arama Butonu - Düzeltilmiş Boyut
    btn_search = ctk.CTkButton(
        search_card, 
        text="Müsait Odaları Ara",
        font=("Poppins", 13, "bold"),
        fg_color="#000b5c", 
        hover_color="#021B6C",
        command=lambda: search_available_rooms(app),
        width=200,  # Sabit genişlik
        height=40,  # Sabit yükseklik
        corner_radius=12
    )
    btn_search.grid(row=0, column=2, rowspan=2, padx=20, pady=10, sticky="e") 

    # --- SONUÇ ALANI ---
    app.landing_results_frame = ctk.CTkFrame(landing_frame, fg_color="transparent")
    app.landing_results_frame.pack(fill="both", expand=True, padx=40, pady=(10, 30))
    
    app.landing_status_label = ctk.CTkLabel(app.landing_results_frame, text="Lütfen yukarıdan tarih seçerek arama yapın.", font=app.font_normal, text_color="#6b7280")
    app.landing_status_label.pack(pady=40)

    app.landing_rooms_scroll = ctk.CTkScrollableFrame(
        app.landing_results_frame, 
        fg_color=app.color_panel,
        corner_radius=12,
        label_text="Müsait Oda Sonuçları",
        label_font=("Poppins", 14, "bold")
    )

    return landing_frame

def _create_stat_card(parent, column, icon, label, value, bg_color, height):
    """Küçük istatistik kartlarını oluşturan yardımcı fonksiyon."""
    
    card_frame = ctk.CTkFrame(parent, fg_color=bg_color, corner_radius=12, height=height)
    card_frame.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
    card_frame.grid_columnconfigure(0, weight=1)
    
    # Değer (Büyük Sayı)
    ctk.CTkLabel(
        card_frame, 
        text=value, 
        font=("Poppins", 28, "bold"), 
        text_color="white",
        anchor="e"
    ).pack(pady=(10, 0), padx=20, fill="x")
    
    # İkon ve Açıklama
    ctk.CTkLabel(
        card_frame, 
        text=f"{icon} {label}", 
        font=("Poppins", 12, "bold"), 
        text_color="white",
        anchor="w"
    ).pack(pady=(0, 10), padx=20, fill="x")


def search_available_rooms(app):
    """Seçilen tarihlere göre müsait odaları arar ve listeyi günceller."""
    try:
        ci_year = int(app.landing_ci_year.get()); ci_month = int(app.landing_ci_month.get()); ci_day = int(app.landing_ci_day.get())
        co_year = int(app.landing_co_year.get()); co_month = int(app.landing_co_month.get()); co_day = int(app.landing_co_day.get())
        check_in = date(ci_year, ci_month, ci_day)
        check_out = date(co_year, co_month, co_day)

        if check_out <= check_in:
            mb.showerror("Hata", "Çıkış tarihi, giriş tarihinden sonra olmalıdır.")
            return
        
        available_rooms = db.get_available_rooms_by_date(check_in, check_out)
        
        _display_room_results(app, available_rooms, check_in, check_out)

    except ValueError:
        mb.showerror("Hata", "Lütfen tüm tarih alanlarını doğru doldurun.")
    except Exception as e:
        mb.showerror("DB/Sorgu Hatası", f"Oda arama sırasında hata oluştu: {e}")


def _display_room_results(app, rooms, check_in, check_out):
    """Müsait odaları listeler ve oda tipi detaylarını gösterir."""
    
    for child in app.landing_rooms_scroll.winfo_children():
        child.destroy()
        
    app.landing_status_label.pack_forget()

    if not rooms:
        app.landing_rooms_scroll.pack_forget()
        app.landing_status_label.configure(text="Seçilen tarihler arasında müsait oda bulunamadı.", text_color="#e74c3c")
        app.landing_status_label.pack(pady=40)
        return

    if not app.landing_rooms_scroll.winfo_ismapped():
        app.landing_rooms_scroll.pack(fill="both", expand=True, pady=10)
    
    # Başlık Çubuğu (Grid)
    header = ctk.CTkFrame(app.landing_rooms_scroll, fg_color="#f0f2f5", corner_radius=6)
    header.grid_columnconfigure(0, weight=0); header.grid_columnconfigure(1, weight=1)
    header.grid_columnconfigure(2, weight=0); header.grid_columnconfigure(3, weight=0)
    header.pack(fill="x", padx=5, pady=(0, 5))
    
    ctk.CTkLabel(header, text="Oda No", font=("Poppins", 11, "bold"), width=80).grid(row=0, column=0, padx=5, pady=5)
    ctk.CTkLabel(header, text="Oda Tipi", font=("Poppins", 11, "bold"), anchor="w").grid(row=0, column=1, padx=5, pady=5, sticky="w")
    ctk.CTkLabel(header, text="Gecelik Fiyat", font=("Poppins", 11, "bold"), width=100).grid(row=0, column=2, padx=5, pady=5)
    ctk.CTkLabel(header, text="Detaylar", font=("Poppins", 11, "bold"), width=120).grid(row=0, column=3, padx=5, pady=5) 

    
    # Oda Satırları
    for i, res_data in enumerate(rooms):
        # Varsayım: res_data = (room_id, room_no, room_type_name, price, capacity, description)
        if len(res_data) < 6:
            room_id, room_no, room_type_name, price = res_data[0:4]
            capacity = "Bilinmiyor"
            description = "Detaylar mevcut değil."
        else:
            room_id, room_no, room_type_name, price, capacity, description = res_data
        
        # Ana Satır Çerçevesi
        row = ctk.CTkFrame(app.landing_rooms_scroll, fg_color="white", corner_radius=6, border_color="#eee", border_width=1)
        row.pack(fill="x", padx=5, pady=3)
        row.grid_columnconfigure(0, weight=0); row.grid_columnconfigure(1, weight=1)
        row.grid_columnconfigure(2, weight=0); row.grid_columnconfigure(3, weight=0)

        # 1. Oda No
        ctk.CTkLabel(row, text=f"#{room_no}", font=("Poppins", 12, "bold"), width=80).grid(row=0, column=0, padx=5, pady=5)
        
        # 2. Tip Adı (Tıklanabilir Buton haline getirildi ve arka planı ayarlandı)
        detail_info = f"Kapasite: {capacity} Kişi\nAçıklama: {description}"
        
        btn_type = ctk.CTkButton(
            row,
            text=room_type_name,
            font=app.font_normal,
            fg_color="#9e80d3", # Vurgulu Arka Plan
            hover_color="#9e80d3",
            text_color="white", # Metin rengi
            anchor="w",
            command=lambda info=detail_info, type_name=room_type_name: mb.showinfo(f"{type_name} Detayları", info)
        )
        btn_type.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # 3. Fiyat
        ctk.CTkLabel(row, text=f"{price:.2f} ₺", font=("Poppins", 12, "bold"), text_color="#16a34a", width=100).grid(row=0, column=2, padx=5, pady=5)
        
        # 4. Detay Sütunu (Boş Bırakıldı)
        ctk.CTkLabel(row, text="", width=120).grid(row=0, column=3, padx=5, pady=5) 
        
        
def open_login_modal(app):
    """Admin Girişi pop-up'ını açar ve tasarımsal olarak iyileştirilmiş login formu gösterir."""
    
    login_modal = ctk.CTkToplevel(app)
    login_modal.title("Admin Girişi")
    login_modal.geometry("400x420") # Boyut, alt butonu rahatça göstermek için artırıldı
    login_modal.transient(app)
    login_modal.grab_set()
    login_modal.resizable(False, False)
    login_modal.lift() 
    
    # Giriş Kartı Çerçevesi (Arka plan rengi beyaz)
    login_frame = ctk.CTkFrame(login_modal, fg_color="#ffffff", corner_radius=12) # CARD_BG
    login_frame.pack(fill="both", expand=True, padx=20, pady=20) 
    
    # --- GÖRSEL İYİLEŞTİRME BAŞLIKLAR ---
    
    # Logo / Başlık
    ctk.CTkLabel(
        login_frame,
        text="BS HOTEL",
        font=("Poppins", 24, "bold"),
        text_color=app.color_accent # Mavi vurgu
    ).pack(pady=(20, 5)) 

    ctk.CTkLabel(
        login_frame,
        text="Yönetim Paneli Girişi",
        font=app.font_subtitle,
        text_color="#888"
    ).pack(pady=(0, 20))
    
    # --- FORM ALANLARI ---

    # Kullanıcı Adı
    ctk.CTkLabel(login_frame, text="Kullanıcı Adı:", font=app.font_normal, anchor="w").pack(fill="x", padx=30, pady=(10, 0))
    entry_user = ctk.CTkEntry(
        login_frame,
        height=40,
        font=app.font_normal,
        fg_color="#fdfdfd", # INPUT_BG
        border_color="#ccc", # INPUT_BORDER
        border_width=1
    )
    entry_user.pack(fill="x", padx=30, pady=(5, 15))
    
    # Şifre
    ctk.CTkLabel(login_frame, text="Şifre:", font=app.font_normal, anchor="w").pack(fill="x", padx=30, pady=(0, 0))
    entry_pass = ctk.CTkEntry(
        login_frame, 
        show="*",
        height=40,
        font=app.font_normal,
        fg_color="#fdfdfd",
        border_color="#ccc",
        border_width=1
    )
    entry_pass.pack(fill="x", padx=30, pady=(5, 25))

    def attempt_login():
        username = entry_user.get()
        password = entry_pass.get()
        
        if not username or not password:
            mb.showerror("Hata", "Kullanıcı adı ve şifre boş bırakılamaz.")
            return

        try:
            is_valid = db.check_admin_credentials(username, password)

            if is_valid: 
                login_modal.destroy()
                app.show_admin_panel() 
            else:
                mb.showerror("Hata", "Giriş başarısız! Kullanıcı adı veya şifre hatalı.")
        
        except Exception as e:
            mb.showerror("Veritabanı Hatası", f"Doğrulama sırasında hata oluştu. Backend kontrolü: {e}")
    
    # Giriş Butonu (Vurgulu)
    ctk.CTkButton(
        login_frame, 
        text="GİRİŞ YAP", 
        command=attempt_login, 
        font=("Poppins", 16, "bold"),
        fg_color="#000b5c", # Koyu mavi
        hover_color="#021B6C",
        height=50, 
        corner_radius=8, 
        text_color="white"
    ).pack(fill="x", padx=30, pady=(15, 20), anchor="s") 
    
# İstatistik Kartı Yardımcı Fonksiyonu
def _create_stat_card(parent, column, icon, label, value, bg_color, height):
    """Küçük istatistik kartlarını oluşturan yardımcı fonksiyon."""
    
    card_frame = ctk.CTkFrame(parent, fg_color=bg_color, corner_radius=12, height=height)
    card_frame.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
    card_frame.grid_columnconfigure(0, weight=1)
    
    # Değer (Büyük Sayı)
    ctk.CTkLabel(
        card_frame, 
        text=value, 
        font=("Poppins", 28, "bold"), 
        text_color="white",
        anchor="e"
    ).pack(pady=(10, 0), padx=20, fill="x")
    
    # İkon ve Açıklama
    ctk.CTkLabel(
        card_frame, 
        text=f"{icon} {label}", 
        font=("Poppins", 12, "bold"), 
        text_color="white",
        anchor="w"
    ).pack(pady=(0, 10), padx=20, fill="x")