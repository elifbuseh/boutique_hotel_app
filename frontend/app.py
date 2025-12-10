import customtkinter as ctk
import tkinter as tk
import tkinter.messagebox as mb
from datetime import date, datetime
from datetime import timedelta
from backend.services import hotel_service as db
from frontend import theme
from frontend.views import dashboard_view, reservations_view, rooms_view, room_types_view, guests_view
from frontend.views import landing_view # Landing View
import sys, traceback

# --- YENI RENK TANIMLARI ---
NEW_ACCENT = "#000b5c" 
NEW_ACCENT_HOVER = "#000b5c" 
ACCENT_TEXT = "#f8fafc" 
# --- YENI RENK TANIMLARI SONU ---

# Tema: LIGHT + pastel
theme.apply_appearance()

# Hata olursa konsola ve diyaloga yaz
def _tk_excepthook(exc_type, exc_value, exc_traceback):
    traceback.print_exception(exc_type, exc_value, exc_traceback)
    try:
        mb.showerror("Hata", f"{exc_type.__name__}: {exc_value}")
    except Exception:
        pass

sys.excepthook = _tk_excepthook


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Poppins fontlarini yukle ---
        theme.load_fonts()

        # Uygulama genelinde kullanacagimiz font setleri
        self.font_header = theme.FONT_SETS["header"]
        self.font_sidebar = theme.FONT_SETS["sidebar"]
        self.font_title = theme.FONT_SETS["title"]
        self.font_subtitle = theme.FONT_SETS["subtitle"]
        self.font_card_type = theme.FONT_SETS["card_type"]
        self.font_card_number = theme.FONT_SETS["card_number"]
        self.font_badge = theme.FONT_SETS["badge"]
        self.font_floor = theme.FONT_SETS["floor"]
        self.font_normal = theme.FONT_SETS["normal"]

        # Modern acik/lila tema
        colors = theme.COLORS
        self.color_bg = colors["bg"]
        self.color_panel = colors["panel"]
        self.color_card = colors["card"]
        self.color_sidebar = colors["sidebar"]
        self.color_sidebar_dark = colors["sidebar_dark"]
        self.color_sidebar_light = colors["sidebar_light"]
        self.color_accent = NEW_ACCENT
        self.color_accent_alt = colors["accent_alt"] 
        self.color_text_main = colors["text_main"]
        
        self.selected_guest_id = None
        self.guest_choice_map = {}
        self.room_choice_map = {}
        self.editing_reservation_id = None
        self.editing_reservation_status = None
        self.selected_room_type_id = None
        self.status_popup = None
        self.guest_form_popup = None
        self.expenses_popup = None 
        self.landing_frame = None # Landing frame referansı

        # Pencere basligi ve boyutu
        self.title("Boutique Hotel Management")
        self.geometry("1150x700")
        self.minsize(1150, 700)
        self.configure(fg_color=self.color_bg)

        # ============================================================
        # ADMIN PANELİ BİLEŞENLERİNİN OLUŞTURULMASI (Admin Paneli Kapalı Başlar)
        # ============================================================
        
        # 1. TOP BAR (Admin İçin)
        self.topbar = ctk.CTkFrame(self, fg_color=self.color_sidebar, corner_radius=10) 
        
        top_left = ctk.CTkFrame(self.topbar, fg_color="transparent")
        top_left.pack(side="left", padx=12, pady=10)
        ctk.CTkLabel(top_left, text="", fg_color="transparent").pack(anchor="w", pady=(4, 4))
        
        top_right = ctk.CTkFrame(self.topbar, fg_color="transparent")
        top_right.pack(side="right", padx=12, pady=10)

        self.entry_search = ctk.CTkEntry(
            top_right, width=240, height=34, font=self.font_normal,
            placeholder_text="Ara (misafir, oda, rezervasyon)", corner_radius=8 
        )
        self.entry_search.pack(side="left", padx=(0, 10))
        self.entry_search.bind("<Return>", lambda event: self.handle_search())
        self.entry_search.bind("<Escape>", lambda event: self.reset_search_box())

        quick_new_res = ctk.CTkButton(
            top_right, text="Yeni Rezervasyon", font=self.font_normal,
            fg_color=self.color_accent, hover_color=NEW_ACCENT_HOVER,
            text_color=ACCENT_TEXT, height=34, corner_radius=8,
            command=self.show_reservations_view
        )
        quick_new_res.pack(side="left")

        # 2. ANA ADMIN FRAME (SIDEBAR + CONTENT'i tutar)
        self.main_admin_frame = ctk.CTkFrame(self, corner_radius=28, fg_color=self.color_panel)

        # ----- SOL SIDEBAR -----
        self.sidebar = ctk.CTkFrame(self.main_admin_frame, width=200, corner_radius=28, fg_color=self.color_sidebar)
        
        logo_label = ctk.CTkLabel(self.sidebar, text="BS HOTEL\nAdmin Paneli", justify="center", font=("Poppins", 15, "bold"), text_color="#f8fafc")
        logo_label.pack(pady=(16, 24))

        nav_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_container.pack(fill="both", expand=True, pady=10, padx=0)

        self.nav_buttons = []
        self.btn_dashboard = self._create_nav_button(nav_container, "🏠 Dashboard", self.show_dashboard)
        self.btn_rooms = self._create_nav_button(nav_container, "🛏️ Oda Yonetimi", self.show_rooms_view)
        self.btn_room_types = self._create_nav_button(nav_container, "🏷️ Oda Tipleri", self.show_room_types_view)
        self.btn_guests = self._create_nav_button(nav_container, "👥 Misafirler", self.show_guests_view)
        self.btn_reservations = self._create_nav_button(nav_container, "🗓️ Rezervasyonlar", self.show_reservations_view)

        # EXIT BUTONU TANIMI
        self.btn_logout = ctk.CTkButton(
            self.sidebar, 
            text="Exit", 
            anchor="w", 
            fg_color=self.color_sidebar_dark, 
            hover_color=self.color_sidebar_dark, 
            text_color="#f8fafc", 
            font=self.font_sidebar, 
            corner_radius=8,
            command=self.handle_exit # Metot bağlandı
        )
        self.btn_logout.pack(fill="x", padx=18, pady=(20, 15), side="bottom")

        # ----- SAG ICERIK ALANI -----
        self.content = ctk.CTkFrame(self.main_admin_frame, corner_radius=24, fg_color=self.color_card)
        
        # Ekranlar (İçerik alanına yerleştirilecek)
        self.dashboard_frame = self.create_dashboard_frame(self.content) 
        self.rooms_frame = self.create_rooms_frame(self.content)
        self.room_types_frame = self.create_room_types_frame(self.content)
        self.guests_frame = self.create_guests_frame(self.content)
        self.reservations_frame = self.create_reservations_frame(self.content)

        # ============================================================
        # BAŞLANGIÇ: LANDING VIEW
        # ============================================================
        self.landing_frame = landing_view.create_landing_frame(self, self)
        self.landing_frame.pack(fill="both", expand=True) # Sadece Landing view gösterilir.


    def show_login(self) -> bool:
        return True
    
    def handle_exit(self):
        """Uygulamayı kapatma işlemini gerçekleştirir (Exit butonu komutu)."""
        if mb.askyesno("Çıkış Onayı", "Uygulamadan çıkmak istediğinizden emin misiniz?"):
            self.quit()

    def show_admin_panel(self):
        """Admin girişi başarılı olduğunda Landing view'i gizleyip paneli gösterir."""
        if self.landing_frame and self.landing_frame.winfo_exists():
            self.landing_frame.pack_forget()

        # Admin Panelini göster
        self.topbar.pack(fill="x", padx=20, pady=(15, 10))
        self.main_admin_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.sidebar.pack(side="left", fill="y", padx=(0, 12), pady=12)
        self.content.pack(side="left", fill="both", expand=True, pady=15, padx=(0, 15))

        # İlk Admin ekranını yükle
        self.show_dashboard() 


    # ============================================================
    # ORTAK YARDIMCI / GORUNUM GIZLEME
    # ============================================================
    def hide_all_frames(self):
        """Tüm içerik çerçevelerini gizler."""
        if hasattr(self, 'dashboard_frame') and self.dashboard_frame.winfo_exists():
            self.dashboard_frame.pack_forget()
        if hasattr(self, 'rooms_frame') and self.rooms_frame.winfo_exists():
            self.rooms_frame.pack_forget()
        if hasattr(self, 'room_types_frame') and self.room_types_frame.winfo_exists():
            self.room_types_frame.pack_forget()
        if hasattr(self, 'guests_frame') and self.guests_frame.winfo_exists():
            self.guests_frame.pack_forget()
        if hasattr(self, 'reservations_frame') and self.reservations_frame.winfo_exists():
            self.reservations_frame.pack_forget()

    # ============================================================
    # ORTAK YARDIMCI / HARCAMALAR POP-UP YÖNETİMİ
    # ============================================================
    def toggle_expenses_popup(self, reservation_id: int, force_show=False):
        """Harcamalar pop-up penceresinin açılmasını/kapanmasını yönetir."""
        if force_show and not self.expenses_popup:
            try:
                self.expenses_popup = ctk.CTkToplevel(self)
                self.expenses_popup.title(f"Rezervasyon Harcamaları (ID: {reservation_id})")
                self.expenses_popup.geometry("800x600") 
                self.expenses_popup.transient(self) 
                self.expenses_popup.configure(fg_color=self.color_panel)
                
                reservations_view.create_expenses_popup_content(self, self.expenses_popup, reservation_id) 
                
                self.expenses_popup.protocol("WM_DELETE_WINDOW", self.close_expenses_popup)
            except Exception as e:
                mb.showerror("Hata", f"Harcama içeriği yüklenemedi: {e}")
                self.close_expenses_popup()

        elif not force_show and self.expenses_popup:
            self.close_expenses_popup()

    def close_expenses_popup(self):
        """Harcamalar pop-up penceresini kapatır ve referansları sıfırlar."""
        if self.expenses_popup:
            self.expenses_popup.destroy()
            self.expenses_popup = None

    # ============================================================
    # REZERVASYON İŞLEMLERİ (CHECK-IN / CHECK-OUT)
    # ============================================================
    def handleCheckIn(self, reservation_id: int):
        """Rezervasyonu CHECKED_IN durumuna getirir."""
        ok = db.update_reservation_status(reservation_id, "CHECKED_IN")
        if ok:
            mb.showinfo("Başarılı", f"Rezervasyon #{reservation_id} giriş yaptı (CHECKED_IN).")
            self.build_reservations_list()
            self.build_room_cards() 
            self.refresh_dashboard()
        else:
            mb.showerror("Hata", f"Rezervasyon #{reservation_id} giriş yaparken hata oluştu.")


    def handleCheckOut(self, reservation_id: int):
        """Rezervasyonu CHECKED_OUT durumuna getirir."""
        ok = db.update_reservation_status(reservation_id, "CHECKED_OUT")
        if ok:
            mb.showinfo("Başarılı", f"Rezervasyon #{reservation_id} çıkış yaptı (CHECKED_OUT).")
            self.build_reservations_list()
            self.build_room_cards() 
            self.refresh_dashboard()
        else:
            mb.showerror("Hata", f"Rezervasyon #{reservation_id} çıkış yaparken hata oluştu.")


    # ============================================================
    # ORTAK YARDIMCI / GORUNUM YONETIMI (Misafir Formu Yönetimi)
    # ============================================================
    def toggle_guest_form(self, force_show=False, is_edit=False):
        """Misafir ekleme formunun pop-up pencerede açılmasını/kapanmasını yönetir."""
        if force_show and not self.guest_form_popup:
            self.guest_form_popup = ctk.CTkToplevel(self)
            self.guest_form_popup.title("Misafir Ekle/Düzenle")
            self.guest_form_popup.geometry("650x450") 
            self.guest_form_popup.transient(self)
            self.guest_form_popup.resizable(False, False)
            self.guest_form_popup.configure(fg_color=self.color_panel)
            guests_view.create_guest_form_content(self, self.guest_form_popup)
            self.guest_form_popup.protocol("WM_DELETE_WINDOW", self.close_guest_form)

            if not is_edit:
                self.reset_guest_form_fields()
        
        elif not force_show and self.guest_form_popup:
            self.close_guest_form()
            
    def close_guest_form(self):
        if self.guest_form_popup:
            self.guest_form_popup.destroy()
            self.guest_form_popup = None
            self.reset_guest_form_fields()

    def reset_guest_form_fields(self):
        self.selected_guest_id = None
        if hasattr(self, 'entry_guest_first_name') and self.entry_guest_first_name.winfo_exists():
            pass
            
    # ============================================================
    # ODA YONETIMI (GÖRÜNÜM)
    # ============================================================
    def create_rooms_frame(self, parent):
        return rooms_view.create_rooms_frame(self, parent)

    def build_room_cards(self):
        rooms_view.build_room_cards(self)

    def open_status_menu(self, event, room_id: int):
        rooms_view.open_status_menu(self, event, room_id)

    def open_reservation_for_room(self, room_id: int, modal=None):
        rooms_view.open_reservation_for_room(self, room_id, modal)


    # ============================================================
    # ODA TIPLERI
    # ============================================================
    def create_room_types_frame(self, parent):
        return room_types_view.create_room_types_frame(self, parent)

    def build_room_type_list(self):
        room_types_view.build_room_type_list(self)

    def populate_room_type_form(self, rt_id):
        room_types_view.populate_room_type_form(self, rt_id)

    def on_room_type_select(self, event):
        room_types_view.on_room_type_select(self, event)

    def save_room_type(self):
        room_types_view.save_room_type(self)

    def delete_room_type(self):
        room_types_view.delete_room_type(self)

    # ============================================================
    # MISAFIRLER
    # ============================================================
    def create_guests_frame(self, parent):
        return guests_view.create_guests_frame(self, parent)

    def build_guest_list(self):
        guests_view.build_guest_list(self)

    def populate_guest_form(self, guest_id):
        """Misafir Düzenleme formunu açar ve seçili misafirin verileriyle doldurur."""
        self.toggle_guest_form(force_show=True, is_edit=True) 
        guests_view.populate_guest_form(self, guest_id)
        
    def on_guest_select(self, event):
        guests_view.on_guest_select(self, event)

    def save_guest(self):
        guests_view.save_guest(self)

    def delete_guest(self, guest_id: int):
        guests_view.delete_guest(self, guest_id)

    # ============================================================
    # REZERVASYONLAR
    # ============================================================
    def create_reservations_frame(self, parent):
        return reservations_view.create_reservations_frame(self, parent)

    def refresh_reservation_choices(self):
        reservations_view.refresh_reservation_choices(self)

    def on_room_change(self, selected_label: str):
        reservations_view.on_room_change(self, selected_label)

    def build_reservations_list(self):
        reservations_view.build_reservations_list(self)

    def save_reservation(self):
        reservations_view.save_reservation(self)

    def cancel_reservation(self, reservation_id: int):
        reservations_view.cancel_reservation(self, reservation_id)

    def undo_checkout(self, reservation_id: int):
        """CHECKED_OUT durumunu tekrar CONFIRMED'e çevirir."""
        ok = db.update_reservation_status(reservation_id, "CONFIRMED")
        if ok:
            mb.showinfo("Güncellendi", f"Rezervasyon #{reservation_id} tekrar 'CONFIRMED' durumuna alındı.")
            self.build_reservations_list()
            self.build_room_cards()
            self.refresh_dashboard()
        else:
            mb.showerror("Hata", f"Rezervasyon #{reservation_id} durum geri alma işlemi başarısız.")

    def start_edit_reservation(self, res_tuple):
        reservations_view.start_edit_reservation(self, res_tuple)

    def reactivate_reservation(self, reservation_id: int):
        reservations_view.reactivate_reservation(self, reservation_id)

    def open_reservation_expenses(self, reservation_id: int):
        reservations_view.open_reservation_expenses(self, reservation_id)


    # ============================================================
    # DASHBOARD
    # ============================================================
    def create_dashboard_frame(self, parent):
        return dashboard_view.create_dashboard_frame(self, parent)

    def refresh_dashboard(self):
        dashboard_view.refresh_dashboard(self)

    # ============================================================
    # GÖRÜNÜM GEÇİŞ METOTLARI
    # ============================================================
    def show_dashboard(self):
        self.hide_all_frames() 
        self.dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_active_nav(self.btn_dashboard)
        self.refresh_dashboard()
        self.reset_search_box()

    def show_rooms_view(self):
        self.hide_all_frames() 
        self.rooms_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_active_nav(self.btn_rooms)
        self.build_room_cards()
        self.reset_search_box()

    def show_room_types_view(self):
        self.hide_all_frames()
        self.room_types_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_active_nav(self.btn_room_types)
        self.build_room_type_list()
        self.reset_search_box()

    def show_guests_view(self):
        self.hide_all_frames()
        self.guests_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_active_nav(self.btn_guests)
        self.build_guest_list()
        self.reset_search_box()

    def show_reservations_view(self):
        self.hide_all_frames()
        self.reservations_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_active_nav(self.btn_reservations)
        self.build_reservations_list()
        self.refresh_reservation_choices()
        self.reset_search_box()

    # ============================================================
    # ORTAK YARDIMCI / GORUNUM GECISLERI YARDIMCISI
    # ============================================================
    def _create_nav_button(self, parent, label: str, command):
        btn = ctk.CTkButton(
            parent,
            text=label,
            width=160,
            height=40,
            corner_radius=8,
            fg_color="transparent",
            hover_color=self.color_sidebar_dark,
            text_color="#e5e7eb",
            font=self.font_sidebar,
            command=command
        )
        btn.pack(fill="x", padx=16, pady=6)
        if not hasattr(self, "nav_buttons"):
            self.nav_buttons = []
        self.nav_buttons.append({"btn": btn, "label": label})
        return btn
    
    def set_active_nav(self, active_btn):
        self.active_nav_btn = active_btn
        for info in getattr(self, "nav_buttons", []):
            btn = info["btn"]
            if btn is active_btn:
                btn.configure(
                    text=info["label"],
                    fg_color=self.color_sidebar_light,
                    text_color="#0b1724",
                    hover_color=self.color_sidebar_light,
                    corner_radius=8
                )
            else:
                btn.configure(
                    text=info["label"],
                    fg_color="transparent",
                    text_color="#e5e7eb",
                    hover_color=self.color_sidebar_dark,
                    corner_radius=8
                )

    def get_room_type_color(self, room_type: str) -> str:
        rt = (room_type or "").upper()
        if "KRAL" in rt:
            return "#fef3c7"
        elif "KING" in rt:
            return "#fde2e4"
        elif "DELUXE" in rt:
            return "#dbeafe"
        elif "STANDART" in rt:
            return "#dcfce7"
        else:
            return "#e5e7eb"

    def get_status_text(self, status: str) -> str:
        s = (status or "").upper()
        if s in ("CLEAN", "AVAILABLE"):
            return "MUSAIT"
        elif s in ("OCCUPIED", "FULL"):
            return "DOLU"
        elif s in ("DIRTY", "NEEDS_CLEANING"):
            return "TEMIZLIK GEREKIYOR"
        elif s in ("MAINTENANCE", "OUT_OF_ORDER"):
            return "BAKIMDA"
        else:
            return s or "BILINMIYOR"

    def handle_search(self):
        """Basit arama kutusu: misafir, oda ve rezervasyonlarda metin arar."""
        query = self.entry_search.get().strip().lower() if hasattr(self, "entry_search") else ""
        if not query:
            return
        results = []

        try:
            # 6 sütun bekliyoruz: gid, first, last, email, phone, tc_no
            guests = db.get_all_guests()
            guest_hits = []
            for gid, first, last, email, phone, tc_no in guests:
                blob = " ".join([str(first or ""), str(last or ""), str(email or ""), str(phone or ""), str(tc_no or "")]).lower()
                if query in blob:
                    guest_hits.append(f"Misafir: {first} {last} (ID: {gid})")
            if guest_hits:
                results.append("Misafirler:\n" + "\n".join(guest_hits[:5]))
        except Exception as e:
            print("Arama (misafir) hatası:", e)

        try:
            # 5 sütun bekliyoruz: rid, room_number, room_type_name, floor, status
            rooms = db.get_all_rooms()
            room_hits = []
            for rid, room_number, room_type_name, floor, status in rooms:
                blob = f"{room_number} {room_type_name or ''} {status or ''}".lower()
                if query in blob:
                    room_hits.append(f"Oda #{room_number} ({room_type_name}) ID:{rid}")
            if room_hits:
                results.append("Odalar:\n" + "\n".join(room_hits[:5]))
        except Exception as e:
            print("Arama (oda) hatası:", e)

        try:
            # Rezervasyon sorgunuzun 8 sütun döndürdüğünü varsayıyorum
            # [res_id, guest_name, room_number, ci, co, status, total_amount, ...]
            reservations = db.get_all_reservations()
            res_hits = []
            for r in reservations:
                # Veritabanından gelen sütun sayısına göre bu indisler değişebilir!
                res_id = r[0]
                guest_names = r[1] or "" # Kontrol edin: misafir adı 1. indiste mi?
                room_no = r[2]
                status = r[5] or ""      # Kontrol edin: durum 5. indiste mi?

                blob = f"{res_id} {guest_names} {room_no} {status}".lower()
                if query in blob:
                    res_hits.append(f"Rez #{res_id}: {guest_names} - Oda #{room_no} - {status}")
            if res_hits:
                results.append("Rezervasyonlar:\n" + "\n".join(res_hits[:5]))
        except Exception as e:
            print("Arama (rezervasyon) hatası:", e)

        if results:
            mb.showinfo("Arama Sonucu", "\n\n".join(results))
        else:
            mb.showinfo("Arama Sonucu", "Eşleşme bulunamadı.")
        self.reset_search_box()

    def reset_search_box(self):
        """Arama kutusunu temizler ve odak dışına alır ki placeholder geri gelsin."""
        try:
            if hasattr(self, "entry_search"):
                self.entry_search.delete(0, "end")
            self.focus_set()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        app = App()
        app.mainloop()
    except Exception as exc:
        import traceback
        print("Uygulama hatası:\n", traceback.format_exc())
        try:
            import tkinter.messagebox as mb
            mb.showerror("Hata", f"Uygulama kapandı:\n{exc}")
        except Exception:
            pass