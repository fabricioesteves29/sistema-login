from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'minha_chave_secreta_super_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:SUA_SENHA@localhost/sistema_login'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False) # Expandido para comportar o hash

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']
        
        # Verifica se e-mail já existe
        if Usuario.query.filter_by(email=email).first():
            flash('E-mail já cadastrado. Faça login.', 'erro')
            return redirect(url_for('cadastro'))

        # Criptografa a senha antes de salvar
        senha_criptografada = generate_password_hash(senha)
        novo_usuario = Usuario(nome=nome, email=email, senha=senha_criptografada)
        
        db.session.add(novo_usuario)
        db.session.commit()
        
        flash('Cadastro realizado com sucesso! Faça seu login.', 'sucesso')
        return redirect(url_for('login'))
    
    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        # Verifica se o usuário existe e se a senha descriptografada bate
        if usuario and check_password_hash(usuario.senha, senha):
            session['usuario_logado'] = usuario.nome
            return redirect(url_for('dashboard'))
        else:
            flash('E-mail ou senha incorretos!', 'erro')
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'usuario_logado' in session:
        return render_template('dashboard.html', nome_usuario=session['usuario_logado'])
    
    flash('Acesso negado. Por favor, faça login.', 'erro')
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('usuario_logado', None)
    flash('Você saiu da sua conta de forma segura.', 'sucesso')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)