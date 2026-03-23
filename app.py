from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# 🔹 Configuration SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 🔹 Modèle Article
class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    contenu = db.Column(db.Text)
    auteur = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(20))
    categorie = db.Column(db.String(50))
    tags = db.Column(db.String(200))

# 🔹 Créer la base
with app.app_context():
    db.create_all()

# 🔹 Créer un article
@app.route('/api/articles', methods=['POST'])
def create_article():
    data = request.get_json()

    if not data or not data.get('titre') or not data.get('auteur'):
        return jsonify({'error': 'Titre et auteur obligatoires'}), 400

    article = Article(
        titre=data.get('titre'),
        contenu=data.get('contenu'),
        auteur=data.get('auteur'),
        date=data.get('date'),
        categorie=data.get('categorie'),
        tags=",".join(data.get('tags', []))
    )

    db.session.add(article)
    db.session.commit()

    return jsonify({"message": "Article créé", "id": article.id}), 201


# 🔹 Lire tous les articles + filtres
@app.route('/api/articles', methods=['GET'])
def get_articles():
    categorie = request.args.get('categorie')
    auteur = request.args.get('auteur')

    query = Article.query

    if categorie:
        query = query.filter_by(categorie=categorie)

    if auteur:
        query = query.filter_by(auteur=auteur)

    articles = query.all()

    result = []
    for a in articles:
        result.append({
            "id": a.id,
            "titre": a.titre,
            "contenu": a.contenu,
            "auteur": a.auteur,
            "date": a.date,
            "categorie": a.categorie,
            "tags": a.tags.split(",") if a.tags else []
        })

    return jsonify(result), 200


# 🔹 Lire un article
@app.route('/api/articles/<int:id>', methods=['GET'])
def get_article(id):
    article = Article.query.get(id)

    if not article:
        return jsonify({"error": "Article non trouvé"}), 404

    return jsonify({
        "id": article.id,
        "titre": article.titre,
        "contenu": article.contenu,
        "auteur": article.auteur,
        "date": article.date,
        "categorie": article.categorie,
        "tags": article.tags.split(",") if article.tags else []
    }), 200


# 🔹 Modifier un article
@app.route('/api/articles/<int:id>', methods=['PUT'])
def update_article(id):
    article = Article.query.get(id)

    if not article:
        return jsonify({"error": "Article non trouvé"}), 404

    data = request.get_json()

    article.titre = data.get('titre', article.titre)
    article.contenu = data.get('contenu', article.contenu)
    article.auteur = data.get('auteur', article.auteur)
    article.categorie = data.get('categorie', article.categorie)

    db.session.commit()

    return jsonify({"message": "Article modifié"}), 200


# 🔹 Supprimer un article
@app.route('/api/articles/<int:id>', methods=['DELETE'])
def delete_article(id):
    article = Article.query.get(id)

    if not article:
        return jsonify({"error": "Article non trouvé"}), 404

    db.session.delete(article)
    db.session.commit()

    return jsonify({"message": "Article supprimé"}), 200


# 🔹 Recherche
@app.route('/api/articles/search', methods=['GET'])
def search_articles():
    query = request.args.get('query', '')

    articles = Article.query.filter(
        Article.titre.contains(query) |
        Article.contenu.contains(query)
    ).all()

    result = []
    for a in articles:
        result.append({
            "id": a.id,
            "titre": a.titre,
            "contenu": a.contenu,
            "auteur": a.auteur
        })

    return jsonify(result), 200


if __name__ == '__main__':
    app.run(debug=True)
