from flask import Blueprint, request, redirect, session, flash, render_template
from base.models.asesoria_model import Asesoria

bp = Blueprint('asesorias', __name__, url_prefix='/asesorias')


@bp.route('/', methods=['GET'])
def listar():
    if 'usuario_id' not in session:
        return redirect('/')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    asesorias = Asesoria.listar_todas(session['usuario_id'])
    return render_template('asesorias/index.html', usuario=usuario, asesorias=asesorias)


@bp.route('/nueva', methods=['GET'])
def nueva():
    if 'usuario_id' not in session:
        return redirect('/')
    from base.models.usuario_model import Usuario
    from base.models.asesoria_model import Asesoria
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    tutores = Asesoria.listar_tutores_disponibles(session['usuario_id'])
    return render_template('asesorias/nueva.html', usuario=usuario, tutores=tutores)


@bp.route('/<int:asesoria_id>', methods=['GET'])
def detalle(asesoria_id):
    if 'usuario_id' not in session:
        return redirect('/')
    asesoria = Asesoria.obtener_por_id(asesoria_id)
    if not asesoria:
        flash('Asesoría no encontrada.', 'cita')
        return redirect('/asesorias')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    tutores = Asesoria.listar_tutores_disponibles(session['usuario_id'])
    return render_template('asesorias/detalle.html', usuario=usuario, asesoria=asesoria, tutores=tutores)


@bp.route('/editar/<int:asesoria_id>', methods=['GET'])
def editar(asesoria_id):
    if 'usuario_id' not in session:
        return redirect('/')
    asesoria = Asesoria.obtener_por_id(asesoria_id)
    if not asesoria or asesoria.usuario_id != session['usuario_id']:
        flash('No puedes editar esta asesoría.', 'cita')
        return redirect('/asesorias')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    tutores = Asesoria.listar_tutores_disponibles(session['usuario_id'])
    return render_template('asesorias/editar.html', usuario=usuario, asesoria=asesoria, tutores=tutores)


@bp.route('/agregar', methods=['POST'])
def agregar():
    if 'usuario_id' not in session:
        return redirect('/')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    data = {
        'materia': request.form.get('materia', '').strip(),
        'fecha': request.form.get('fecha'),
        'solicitante': f"{usuario.nombre} {usuario.apellido}",
        'duracion': request.form.get('duracion'),
        'descripcion': request.form.get('descripcion', '').strip(),
        'tutor_id': int(request.form.get('tutor_id', 0)) if request.form.get('tutor_id') else None,
        'usuario_id': session['usuario_id'],
    }
    res = Asesoria.crear(data)
    if not res:
        flash('No se pudo crear la asesoría. Revisa los datos.', 'cita')
    else:
        flash('¡Asesoría creada!', 'exito')
    return redirect('/asesorias')


@bp.route('/actualizar/<int:asesoria_id>', methods=['POST'])
def actualizar(asesoria_id):
    if 'usuario_id' not in session:
        return redirect('/')
    from base.models.usuario_model import Usuario
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    data = {
        'materia': request.form.get('materia', '').strip(),
        'fecha': request.form.get('fecha'),
        'solicitante': f"{usuario.nombre} {usuario.apellido}",
        'duracion': request.form.get('duracion'),
        'descripcion': request.form.get('descripcion', '').strip(),
        'tutor_id': int(request.form.get('tutor_id', 0)) if request.form.get('tutor_id') else None,
    }
    res = Asesoria.editar(asesoria_id, session['usuario_id'], data)
    flash('Asesoría actualizada exitosamente.', 'exito')
    return redirect('/asesorias')


@bp.route('/eliminar/<int:asesoria_id>', methods=['POST'])
def eliminar(asesoria_id):
    if 'usuario_id' not in session:
        return redirect('/')
    Asesoria.borrar(asesoria_id, session['usuario_id'])
    flash('Asesoría eliminada.', 'exito')
    return redirect('/asesorias')


@bp.route('/cambiar-tutor/<int:asesoria_id>', methods=['POST'])
def cambiar_tutor(asesoria_id):
    if 'usuario_id' not in session:
        return redirect('/')
    asesoria = Asesoria.obtener_por_id(asesoria_id)
    if not asesoria or asesoria.usuario_id != session['usuario_id']:
        flash('No puedes cambiar el tutor de esta asesoría.', 'cita')
        return redirect('/asesorias')
    
    nuevo_tutor_id = request.form.get('tutor_id')
    if not nuevo_tutor_id:
        flash('Debes seleccionar un tutor.', 'cita')
        return redirect(f'/asesorias/{asesoria_id}')
    
    # Validar que el tutor seleccionado sea diferente al actual
    if int(nuevo_tutor_id) == asesoria.tutor_id:
        flash('Ya tienes ese tutor asignado.', 'cita')
        return redirect(f'/asesorias/{asesoria_id}')
    
    # Actualizar solo el tutor
    query = "UPDATE asesorias SET tutor_id=%(tutor_id)s WHERE id=%(id)s AND usuario_id=%(uid)s;"
    from base.config.mysqlconnection import connectToMySQL
    from base.models.asesoria_model import get_db_name
    result = connectToMySQL(get_db_name()).query_db(query, {
        "tutor_id": int(nuevo_tutor_id),
        "id": asesoria_id,
        "uid": session['usuario_id']
    })
    
    if result is not False:
        flash('Tutor cambiado exitosamente.', 'exito')
    else:
        flash('No se pudo cambiar el tutor.', 'cita')
    
    return redirect(f'/asesorias/{asesoria_id}')
