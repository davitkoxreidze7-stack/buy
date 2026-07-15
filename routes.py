from flask import flash, redirect, render_template, url_for, abort
from flask_login import login_required, current_user, login_user, logout_user
from ext import app, db
from forms import BookForm, RegisterForm, LoginForm
from models import Book, User


@app.route("/")
def home():
    books = Book.query.filter_by(status='available').all()
    return render_template("home.html", books=books)


@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.password == form.password.data:
            login_user(user)
            flash('ავტორიზაცია წარმატებით გაიარეთ!', 'success')
            return redirect(url_for('home'))
        else:
            flash('არასწორი სახელი ან პაროლი', 'danger')
    return render_template("login.html", form=form)


@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)).first()
        if existing_user:
            flash('მომხმარებელი ამ სახელით ან ელ-ფოსტით უკვე არსებობს', 'danger')
            return render_template("register.html", form=form)

        new_user = User(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash('რეგისტრაცია წარმატებით დასრულდა! შეგიძლიათ შეხვიდეთ', 'success')
        return redirect(url_for('login'))
    return render_template("register.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash('თქვენ გამოხვედით სისტემიდან', 'info')
    return redirect(url_for('home'))


@app.route('/add-book', methods=['GET', 'POST'])
@login_required
def add_book():
    form = BookForm()
    if form.validate_on_submit():
        img_url = form.image_url.data.strip() if form.image_url.data and form.image_url.data.strip() else 'https://images.unsplash.com/photo-1543002588-bfa74002ed7e?q=80&w=400'

        new_book = Book(
            title=form.title.data.strip(),
            author=form.author.data.strip(),
            category=form.category.data,
            price=form.price.data if form.price.data is not None else 0.0,
            image_url=img_url,
            target_book_title=form.target_book_title.data.strip() if form.target_book_title.data else None,
            owner_id=current_user.id
        )
        db.session.add(new_book)
        db.session.commit()
        flash('წიგნი წარმატებით დაემატა კატალოგში!', 'success')
        return redirect(url_for('home'))
    return render_template('add_book.html', form=form)


@app.route("/buy-book/<int:book_id>", methods=['POST'])
@login_required
def buy_book(book_id):
    book = Book.query.get_or_404(book_id)

    if book.owner_id == current_user.id:
        flash('თქვენივე განთავსებულ წიგნს ვერ შეიძენთ!', 'danger')
        return redirect(url_for('home'))

    book.status = 'sold'
    db.session.commit()

    flash(f'თქვენ წარმატებით შეიძინეთ წიგნი: "{book.title}"!', 'success')
    return redirect(url_for('home'))


@app.route("/admin")
@login_required
def admin_panel():
    if not current_user.is_admin:
        abort(403)

    total_users = User.query.count()
    total_books = Book.query.count()
    total_exchanges = Book.query.filter_by(status='sold').count()

    return render_template('admin.html', total_users=total_users, total_books=total_books,
                           total_exchanges=total_exchanges)


@app.route("/matches")
@login_required
def check_matches():
    user_books = Book.query.filter_by(owner_id=current_user.id, status='available').all()
    matches = []
    for my_book in user_books:
        if my_book.target_book_title:
            potential_match = Book.query.filter(
                Book.title.ilike(f"%{my_book.target_book_title}%"),
                Book.target_book_title.ilike(f"%{my_book.title}%"),
                Book.owner_id != current_user.id,
                Book.status == 'available'
            ).first()
            if potential_match:
                matches.append({
                    'my_book': my_book,
                    'matched_book': potential_match,
                    'peer': potential_match.owner
                })
    return render_template('matches.html', matches=matches)