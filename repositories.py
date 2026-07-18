import psycopg2
from psycopg2.extras import DictCursor

class UserRepository:
    def __init__(self, conn):
        self.conn = conn

    def get_all(self):
        """Возвращает всех пользователей."""
        with self.conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("SELECT * FROM users ORDER BY id")
            # Превращаем каждую строку в словарь и возвращаем список
            return [dict(row) for row in cur]
        
    def find(self, user_id):
        """Находит пользователя по ID. Возвращает словарь или None."""
        with self.conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            return dict(row) if row else None
        
    def get_by_name(self, search_term=""):
        """Ищет пользователей по части имени (регистронезависимо)."""
        with self.conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute(
                "SELECT * FROM users WHERE name ILIKE %s",
                (f"%{search_term}%",),
            )
            return [dict(row) for row in cur]
        
    def save(self, user):
        """Сохраняет пользователя (создаёт или обновляет)."""
        if "id" in user and user["id"]:
            self._update(user)
        else:
            self._create(user)

    def _update(self, user):
        """Обновляет существующего пользователя."""
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE users SET name = %s, email = %s WHERE id = %s",
                (user["name"], user["email"], user["id"]),
            )
        self.conn.commit()
    
    def _create(self, user):
        """Создаёт нового пользователя и присваивает ему ID."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id",
                (user["name"], user["email"]),
            )
            user["id"] = cur.fetchone()[0]
        self.conn.commit()

    def delete(self, user_id):
        """Удаляет пользователя по ID."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
            deleted = cur.rowcount > 0
        self.conn.commit()
        return deleted