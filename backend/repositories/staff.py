# backend/repositories/staff.py

from psycopg2 import Error
from backend.database import get_connection, _handle_error

# NOT: Şifreleri daima HASHLEYEREK saklamalısınız. 
# Bu örnek, veritabanında şifrenin düz metin (plain text) olarak saklandığını varsayar.

def check_admin_credentials(username: str, password: str) -> bool:
    """
    Staff tablosunda verilen kullanıcı adı ve şifreye sahip aktif bir admin/staff kaydı kontrol eder.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Eğer admin/yetkili rolü/sütunu varsa ekleyin (Örn: WHERE is_active = TRUE AND is_admin = TRUE)
        cursor.execute(
            """
            SELECT COUNT(id) FROM staff
            WHERE username = %s AND password_hash = %s AND is_active = TRUE;
            """,
            (username, password) # NOT: Düz metin şifreler güvensizdir!
        )
        count = cursor.fetchone()[0]
        return count > 0

    except Error as e:
        _handle_error("Admin doğrulama hatası:", e)
        return False
    finally:
        if conn:
            conn.close()