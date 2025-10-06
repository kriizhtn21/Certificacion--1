from base.config.mysqlconnection import connectToMySQL
from dotenv import load_dotenv
from flask import flash
import os
from datetime import datetime

load_dotenv()


def get_db_name():
    return os.getenv("MYSQL_DB", "viajes")


class Asesoria:
    def __init__(self, data):
        self.id = data['id']
        self.materia = data['materia']
        self.fecha = data.get('fecha')
        self.solicitante = data.get('solicitante')
        self.duracion = data.get('duracion')
        self.descripcion = data.get('descripcion')
        self.tutor_id = data.get('tutor_id')
        self.usuario_id = data['usuario_id']
        self.creado_en = data.get('created_at')
        self.actualizado_en = data.get('updated_at')
        # Resolver nombre del tutor
        self.tutor_nombre = data.get('tutor_nombre')

    @staticmethod
    def validar_form(data):
        # Validaciones básicas y simples
        errors = []
        
        # Materia
        materia = data.get('materia', '').strip()
        if len(materia) < 2:
            errors.append('La materia debe tener al menos 2 caracteres')
            
        # Fecha
        if not data.get('fecha'):
            errors.append('La fecha es obligatoria')
        else:
            from datetime import datetime, date
            try:
                fecha_asesoria = datetime.strptime(data.get('fecha'), '%Y-%m-%d').date()
                fecha_hoy = date.today()
                if fecha_asesoria < fecha_hoy:
                    errors.append('No puedes crear asesorías para fechas pasadas')
            except ValueError:
                errors.append('Formato de fecha inválido')
            
        # Duración
        duracion = data.get('duracion')
        if not duracion:
            errors.append('La duración es obligatoria')
        else:
            try:
                duracion_int = int(duracion)
                if duracion_int <= 0:
                    errors.append('La duración debe ser mayor a 0 horas')
                elif duracion_int > 8:
                    errors.append('La duración máxima es de 8 horas')
            except:
                errors.append('La duración debe ser un número válido')
                
        # Descripción
        descripcion = data.get('descripcion', '').strip()
        if not descripcion:
            errors.append('Las notas son obligatorias')
        elif len(descripcion) > 50:
            errors.append('Las notas no pueden tener más de 50 caracteres')
            
        # Tutor
        if not data.get('tutor_id'):
            errors.append('Debes seleccionar un tutor')
            
        # Mostrar errores
        for error in errors:
            flash(error, 'cita')
            
        return len(errors) == 0

    @classmethod
    def crear(cls, data):
        if not cls.validar_form(data):
            return False
        query = (
            "INSERT INTO asesorias (materia, fecha, solicitante, duracion, descripcion, tutor_id, usuario_id) "
            "VALUES (%(materia)s, %(fecha)s, %(solicitante)s, %(duracion)s, %(descripcion)s, %(tutor_id)s, %(usuario_id)s);"
        )
        result = connectToMySQL(get_db_name()).query_db(query, data)
        print(f"[DEBUG] Asesoría creada con ID: {result}")
        return result

    @classmethod
    def listar_todas(cls, usuario_id):
        # Mostrar todas las asesorías (futuras y pasadas)
        query = (
            "SELECT a.*, COALESCE(a.solicitante, CONCAT(u.nombre,' ',u.apellido)) AS solicitante_nombre, "
            "CONCAT(t.nombre,' ',t.apellido) AS tutor_nombre "
            "FROM asesorias a "
            "JOIN usuarios u ON u.id = a.usuario_id "
            "JOIN usuarios t ON t.id = a.tutor_id "
            "ORDER BY a.fecha ASC, a.created_at DESC;"
        )
        rows = connectToMySQL(get_db_name()).query_db(query, {"uid": usuario_id})
        print(f"[DEBUG] Consulta listar_todas - Usuario ID: {usuario_id}")
        print(f"[DEBUG] Filas encontradas: {len(rows) if rows else 0}")
        if rows:
            for row in rows:
                print(f"[DEBUG] Asesoría: {row.get('materia')} - Fecha: {row.get('fecha')} - Usuario: {row.get('usuario_id')}")
        if not rows:
            return []
        return [cls(r) for r in rows]

    @classmethod
    def obtener_por_id(cls, asesoria_id):
        query = (
            "SELECT a.*, COALESCE(a.solicitante, CONCAT(u.nombre,' ',u.apellido)) AS solicitante_nombre, "
            "CONCAT(t.nombre,' ',t.apellido) AS tutor_nombre "
            "FROM asesorias a "
            "JOIN usuarios u ON u.id = a.usuario_id "
            "JOIN usuarios t ON t.id = a.tutor_id "
            "WHERE a.id=%(id)s;"
        )
        rows = connectToMySQL(get_db_name()).query_db(query, {"id": asesoria_id})
        if not rows:
            return None
        return cls(rows[0])

    @classmethod
    def editar(cls, asesoria_id, usuario_id, data):
        query = (
            "UPDATE asesorias SET materia=%(materia)s, fecha=%(fecha)s, "
            "solicitante=%(solicitante)s, duracion=%(duracion)s, descripcion=%(descripcion)s, tutor_id=%(tutor_id)s "
            "WHERE id=%(id)s AND usuario_id=%(uid)s;"
        )
        data['id'] = asesoria_id
        data['uid'] = usuario_id
        connectToMySQL(get_db_name()).query_db(query, data)
        return True

    @classmethod
    def listar_tutores_disponibles(cls, usuario_actual_id):
        """Lista todos los usuarios excepto el actual para selección de tutor"""
        query = (
            "SELECT id, CONCAT(nombre,' ',apellido) AS nombre_completo "
            "FROM usuarios WHERE id != %(uid)s ORDER BY nombre, apellido;"
        )
        rows = connectToMySQL(get_db_name()).query_db(query, {"uid": usuario_actual_id})
        return rows or []

    @classmethod
    def borrar(cls, asesoria_id, usuario_id):
        query = "DELETE FROM asesorias WHERE id=%(id)s AND usuario_id=%(uid)s;"
        return connectToMySQL(get_db_name()).query_db(query, {"id": asesoria_id, "uid": usuario_id})
