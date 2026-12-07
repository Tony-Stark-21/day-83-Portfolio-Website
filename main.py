import smtplib
import traceback
from email.message import EmailMessage

from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_bootstrap import Bootstrap5, Bootstrap
from flask_login import UserMixin, LoginManager, login_user, logout_user, current_user, login_required
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, URLField
from wtforms.validators import DataRequired, URL
from werkzeug.security import check_password_hash, generate_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY','dev-fallback-secret-key')
bootstrap = Bootstrap5(app)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DB_URI', 'sqlite:///database.db')
login_manager = LoginManager()
login_manager.init_app(app)
EMAIL_USERNAME = os.environ.get('EMAIL_USERNAME')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')


# after the above requirements next is creating a database for only admin.
# the admin user record will need its username and password apparently.
# the projects will have its respective id, title , short_description , Programming languages tags, github link.
# My login form is gonna be simple then after the login every project will have a delete tag or ico beside it and there will also be a new project button which will show blocks for inputting the respective texts.
# Home route will be normal showing the normal things.
# Login and logout pages for the admin is something that i have to hide somehow.
# the add delete and edit will only be available for the admin that is i have to use loginrequired decorator.
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)

class User(UserMixin, db.Model):
    __tablename__ = 'portfolio_admin'
    id : Mapped[int] = db.Column(db.Integer, primary_key=True)
    username : Mapped[str] = mapped_column(db.String(64), unique=True, nullable=False)
    password : Mapped[str] = mapped_column(db.String(250), nullable=False)

class Project(db.Model):
    __tablename__ = 'projects'
    id : Mapped[int] =mapped_column(Integer, primary_key=True)
    title : Mapped[str] = mapped_column(String(64), nullable=False)
    short_description : Mapped[str] = mapped_column(String(300), nullable=False)
    tags : Mapped[str] = mapped_column(String(64), nullable=False)
    github_link : Mapped[str] = mapped_column(String(250), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class ProjectForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    short_description = TextAreaField('Short Description', validators=[DataRequired()])
    tags = StringField('Tags', validators=[DataRequired()])
    github_link = URLField('GitHub Link', validators=[DataRequired()])
    submit = SubmitField('Project')


with app.app_context():
    db.create_all()
    if db.session.execute(db.select(User)).scalar() is None:
        new = User(
            username = "admin",
            password = generate_password_hash("thegoat",method='pbkdf2:sha256',salt_length=8)
        )
        db.session.add(new)
        db.session.commit()


@app.route('/', methods=['GET', 'POST'])
def home():
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        check = db.session.execute(db.select(User).where(User.username == username))
        user = check.scalar()
        if not user:
            flash("That user does not exist, please try again.")
            return redirect(url_for('admin_login'))
        # Password incorrect
        elif not check_password_hash(user.password, password):
            flash("This is for admins.If you're not an admin, go to the home page")
            return redirect(url_for('admin_login'))
        else:
            login_user(user)
            return redirect(url_for('home'))
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    form = ProjectForm()
    if form.validate_on_submit():
        new_project = Project(
            title=form.title.data,
            short_description = form.short_description.data,
            tags = form.tags.data,
            github_link = form.github_link.data,
        )
        db.session.add(new_project)
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('make_project.html', form=form)



@app.route('/edit/<int:project_id>', methods=['GET', 'POST'])
@login_required
def edit(project_id):
    post = db.get_or_404(Project, project_id)
    edit_form = ProjectForm(
        title=post.title,
        short_description=post.short_description,
        tags=post.tags,
        github_link=post.github_link,
    )
    if edit_form.validate_on_submit():
        post.title = edit_form.title.data
        post.short_description = edit_form.short_description.data
        post.tags = edit_form.tags.data
        post.github_link = edit_form.github_link.data
        db.session.commit()
        return redirect(url_for("home", post_id=post.id))
    return render_template("make_project.html", form=edit_form, is_edit=True, current_user=current_user)

@app.route('/delete/<int:project_id>')
@login_required
def delete(project_id):
    post_to_delete = db.get_or_404(Project, project_id)
    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for("home"))

@app.route("/about")
def about():
    return render_template("about.html", current_user=current_user)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    image_file = "contact-bg.jpg"
    if request.method == "POST":
        data = request.form
        print(f"Name: {data.get('name')}")
        print(f"Email: {data.get('email')}")
        print(f"Phone: {data.get('phone')}")
        print(f"Message: {data.get('message')}")

        # Safety fallback check so empty form elements don't crash the server
        send_email(
            data.get("name", "Anon"),
            data.get("email", ""),
            data.get("phone", ""),
            data.get("message", ""),
        )

        return render_template(
            "contact.html",
            header_image=image_file,
            post=None,
            msg_sent=True,  # Triggers Day 60 'Successfully sent message' h1
        )
    return render_template(
        "contact.html",
        header_image=image_file,
        post=None,
        msg_sent=False,
        page_title="Contact"
    )
#
def send_email(name, email, phone, message):
    email_message = f"Name: {name}\nEmail: {email}\nPhone: {phone}\nMessage: {message}"
    # FIXED: Added the required explicit port 587 for standard Gmail TLS connections
    try:
        msg = EmailMessage()
        msg["Subject"] = "New message from my blog"
        msg["From"] = EMAIL_USERNAME
        msg["To"] = EMAIL_USERNAME
        msg.set_content(email_message)
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as connection:
            connection.ehlo()
            connection.starttls()
            connection.ehlo()
            connection.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            connection.send_message(msg)
    except Exception as e:
        traceback.print_exc()




if __name__ == "__main__":
    app.run(debug=True)