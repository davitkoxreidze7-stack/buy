from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, Email, EqualTo, Optional


class BookForm(FlaskForm):
    title = StringField('წიგნის სათაური', validators=[DataRequired(), Length(max=150)])
    author = StringField('ავტორი', validators=[DataRequired(), Length(max=100)])
    category = SelectField('კატეგორია', choices=[
        ('academic', 'აკადემიური/სასწავლო'),
        ('fiction', 'მხატვრული ლიტერატურა'),
        ('other', 'სხვა')
    ], validators=[DataRequired()])
    price = FloatField('სიმბოლური ფასი (0 თუ გაცვლაა)', default=0.0)

    # მოიხსნა URL() შემოწმება შეცდომების თავიდან ასაცილებლად
    image_url = StringField('წიგნის ფოტოს URL (ლინკი)', validators=[Optional()])

    target_book_title = StringField('რა წიგნში გაცვლიდით? (სასურველი სათაური)', validators=[Length(max=150)])
    submit = SubmitField('პლატფორმაზე განთავსება')


class LoginForm(FlaskForm):
    username = StringField('მომხმარებლის სახელი', validators=[DataRequired(), Length(min=4, max=50)])
    password = PasswordField('პაროლი', validators=[DataRequired()])
    submit = SubmitField('შესვლა')


class RegisterForm(FlaskForm):
    username = StringField('მომხმარებლის სახელი', validators=[DataRequired(), Length(min=4, max=50)])
    email = StringField('ელ-ფოსტა', validators=[DataRequired(), Email()])
    password = PasswordField('პაროლი', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('გაიმეორეთ პაროლი', validators=[DataRequired(), EqualTo('password',
                                                                                             message='პაროლები უნდა ემთხვეოდეს')])
    submit = SubmitField('რეგისტრაცია')