"""
UI katmanının çağıracağı servis/facade.
Repository fonksiyonlarını toplayıp aynı isimlerle dışarı verir.
"""

from datetime import date
from backend import database
from backend.repositories import (
    rooms as rooms_repo,
    room_types as room_types_repo,
    guests as guests_repo,
    reservations as reservations_repo,
    dashboard as dashboard_repo,
    # YENİ EKLENEN IMPORT: Staff repository'yi import ediyoruz
    staff as staff_repo, 
)

# Bağlantı/doğrudan erişmesi gereken noktalar için dışarı açıyoruz
get_connection = database.get_connection
last_error = database.last_error


# ROOMS
def get_all_rooms():
    return rooms_repo.get_all_rooms()

def get_room_details(room_id: int): # Room detayı çekme (rooms_view'da kullanılıyor)
    return rooms_repo.get_room_details(room_id)

def update_room_status(room_id: int, new_status: str) -> bool:
    return rooms_repo.update_room_status(room_id, new_status)


def get_free_rooms():
    return rooms_repo.get_free_rooms()


def get_nightly_price_for_room(room_id: int) -> float | None:
    return rooms_repo.get_nightly_price_for_room(room_id)

def get_room_capacity(room_id: int) -> int | None:
    return rooms_repo.get_room_capacity(room_id)


# ROOM TYPES
def get_all_room_types():
    return room_types_repo.get_all_room_types()


def insert_room_type(name: str, description: str | None, base_price: float, capacity: int) -> int | None:
    return room_types_repo.insert_room_type(name, description, base_price, capacity)


def update_room_type(rt_id: int, name: str, description: str | None, base_price: float, capacity: int) -> bool:
    return room_types_repo.update_room_type(rt_id, name, description, base_price, capacity)


def delete_room_type(rt_id: int) -> bool:
    return room_types_repo.delete_room_type(rt_id)


# GUESTS
def get_all_guests():
    return guests_repo.get_all_guests()

def get_guest_by_id(guest_id: int):
    return guests_repo.get_guest_by_id(guest_id) # Misafir bilgisi çekme

def insert_guest(first_name: str, last_name: str, email: str = None, phone: str = None, tc_no: str = None) -> int | None:
    return guests_repo.insert_guest(first_name, last_name, email, phone, tc_no)


def update_guest(guest_id: int, first_name: str, last_name: str, email: str = None, phone: str = None, tc_no: str = None) -> bool:
    return guests_repo.update_guest(guest_id, first_name, last_name, email, phone, tc_no)


def delete_guest(guest_id: int) -> bool:
    return guests_repo.delete_guest(guest_id)


def get_guests_without_reservation():
    return guests_repo.get_guests_without_reservation()


# RESERVATIONS
def get_all_reservations():
    return reservations_repo.get_all_reservations()


def room_has_conflict(
    room_id: int,
    check_in: date,
    check_out: date,
    exclude_reservation_id: int | None = None,
    requested_guest_count: int = 1,
) -> bool:
    return reservations_repo.room_has_conflict(
        room_id,
        check_in,
        check_out,
        exclude_reservation_id,
        requested_guest_count,
    )


def insert_reservation(
    guest_id: int,
    room_id: int,
    check_in: date,
    check_out: date,
    nightly_amount: float,
    guest_ids: list[int] | None = None,
    status: str = "CONFIRMED",
) -> int | None:
    return reservations_repo.insert_reservation(
        guest_id,
        room_id,
        check_in,
        check_out,
        nightly_amount,
        guest_ids,
        status,
    )


def update_reservation(
    reservation_id: int,
    guest_id: int,
    room_id: int,
    check_in: date,
    check_out: date,
    nightly_amount: float,
    guest_ids: list[int] | None = None,
    status: str = "CONFIRMED",
) -> bool:
    return reservations_repo.update_reservation(
        reservation_id,
        guest_id,
        room_id,
        check_in,
        check_out,
        nightly_amount,
        guest_ids,
        status,
    )


def update_reservation_status(reservation_id: int, new_status: str) -> bool:
    return reservations_repo.update_reservation_status(reservation_id, new_status)


def get_reservation_by_id(reservation_id: int): # Rezervasyon detayı çekme
    return reservations_repo.get_reservation_by_id(reservation_id)

def get_reservation_pricing(reservation_id: int):
    return reservations_repo.get_reservation_pricing(reservation_id)

def get_reservation_charges(reservation_id: int):
    return reservations_repo.get_reservation_charges(reservation_id)

def get_services():
    # Folio/Harcama Yönetimi için hizmetleri getirir
    return reservations_repo.get_services() 

def add_reservation_charge(reservation_id: int, service_id: int, quantity: int = 1, price: float | None = None) -> bool:
    return reservations_repo.add_reservation_charge(reservation_id, service_id, quantity, price)

def update_reservation_charge(folio_id: int, reservation_id: int, service_id: int, quantity: int = 1, price: float | None = None) -> bool:
    return reservations_repo.update_reservation_charge(folio_id, reservation_id, service_id, quantity, price)

def delete_reservation_charge(folio_id: int, reservation_id: int) -> bool:
    return reservations_repo.delete_reservation_charge(folio_id, reservation_id)


# DASHBOARD
def get_dashboard_stats():
    return dashboard_repo.get_dashboard_stats()


def get_yearly_reservation_stats(year: int | None = None):
    return dashboard_repo.get_yearly_reservation_stats(year)


# MÜŞTERİ/LANDING VİEW İÇİN YENİ METOTLAR
def get_available_rooms_by_date(check_in_date: date, check_out_date: date):
    """
    Landing View tarafından kullanılan metot. 
    Müsait oda sorgusunu reservations_repo'dan çağırır.
    """
    return reservations_repo.get_available_rooms_by_date(check_in_date, check_out_date)

# STAFF / ADMIN (YENİ EKLENEN BLOK)
def check_admin_credentials(username: str, password: str) -> bool:
    """
    Admin (Staff) giriş bilgilerini kontrol eder.
    Bu, staff_repo'da tanımlı check_admin_credentials metotunu çağırır.
    """
    return staff_repo.check_admin_credentials(username, password)