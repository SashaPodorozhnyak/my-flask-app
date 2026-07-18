import json
import uuid
from flask import Flask, redirect, render_template, request, url_for, flash, get_flashed_messages
import psycopg2
from repositories import UserRepository
from dotenv import load_dotenv  # Импортируем dotenv
import os

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["DEBUG"] = os.getenv("DEBUG", "False") == "True"
app.config["DATABASE_URL"] = os.getenv("DATABASE_URL")
DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql://sasha:sasha0512@localhost:5432/hexlet')



conn = psycopg2.connect(DATABASE_URL)
# Это callable WSGI-приложение

# устанавливаем секретный ключ для работы с сессиями
app.secret_key = "secret_key"
#открываем файл для чтения
conn = psycopg2.connect(DATABASE_URL)
repo = UserRepository(conn)

def validate(user):
    errors = {}
    if not user['name']:
        errors['name'] = "Can't be blank"
    if not user['email']:
        errors['email'] = "Can't be blank"
    if len(user['name']) <= 4:
        errors['name'] = 'Nickname must be grater than 4 characters'
    return errors

@app.route('/users/new')
def users_new():
    # DEBUG: логируем GET-запрос формы добавления
    app.logger.debug("GET /users/new — форма добавления пользователя")
    user = {'name': '', 'email': ''}
    errors = {}
    return render_template(
        'users/new.html',
        user=user,
        errors=errors,
    )


@app.route('/')
def index():
    # DEBUG: логируем каждый GET-запрос к главной
    app.logger.debug("GET / — главная страница")
    #return render_template('users/index.html')
    return "Welcome to Flask!"


@app.route("/users")
def users_index():
    # DEBUG: логируем запрос к списку пользователей
    app.logger.debug("GET /users — запрос списка пользователей")
    search_term = request.args.get('search', '').strip().lower()
    # DEBUG: логируем параметр поиска
    if search_term:
        app.logger.debug(f"GET /users — поиск по запросу: '{search_term}'")
    # Фильтруем пользователей
    if  search_term:
        users = repo.get_by_name(search_term)
    else:
        users = repo.get_all()
        # DEBUG: логируем количество всех пользователей
        app.logger.debug(f"GET /users — отображение всех {len(users)} пользователей")

    #извлекаем for post users выплывающий мессадж
    messages = get_flashed_messages(with_categories=True)
    return render_template(
        'users/index.html', 
        users=users,
        search_term=search_term,
        messages=messages
    )


@app.route('/users/<user_id>')
def users_show(user_id):
    user = repo.find(user_id)
    if user is None:
        return 404
    return render_template('users/show.html', user_id=user['id'], username=user['name'], email=user['email'])


@app.route("/users/<id>/edit")
def users_edit(id):
    user = repo.find(id)
    errors = []
    return render_template(
        "users/edit.html",
        user=user,
        errors=errors,
    )


@app.post("/users/<id>/patch")
def users_patch(id):
    data = request.form.to_dict()
    user = repo.find(id)
    errors = validate(data)
    if errors:
        return render_template(
            "user/edit.html",
            user=user,
            errors=errors,
        ), 422

    # Ручное копирование данных из формы в нашу сущность
    user["name"] = data["name"]
    repo.save(user)
    flash("user has been updated", "success")
    return redirect(url_for("users_index"))


@app.post("/users/<id>/delete")
def users_delete(id):
    repo.delete(id)
    flash("User has been deleted", "success")
    return redirect(url_for("users_index"))

@app.post('/users')
def users_post():
    # DEBUG: логируем POST-запрос на добавление
    app.logger.debug("POST /users — попытка добавления")
    user_data = request.form.to_dict()
    errors = validate(user_data)

    if errors:
        app.logger.error(f"POST /users — ошибка ввода данных")
        return render_template(
            'users/new.html',
            user=user_data,
            errors=errors,
        ), 422
    flash("User was added successfully", "success")
    user = {"name": user_data["name"], "email": user_data["email"]}
    repo.save(user)
    return redirect(url_for('users_index'), code=302)

