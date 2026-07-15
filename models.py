from flask_login import UserMixin, LoginManager
from ext import app, db

login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    owned_books = db.relationship('Book', foreign_keys='Book.owner_id', backref='owner', lazy=True)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='available')
    price = db.Column(db.Float, default=0.0)
    image_url = db.Column(db.String(500), nullable=True,
                          default='https://images.unsplash.com/photo-1543002588-bfa74002ed7e?q=80&w=400')

    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    target_book_title = db.Column(db.String(150), nullable=True)