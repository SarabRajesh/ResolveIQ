"""Train a small text classifier from labelled example complaints."""
from pathlib import Path
import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

DATA = Path(__file__).with_name('training_data.csv')


def load_data():
    with DATA.open(encoding='utf-8', newline='') as file:
        rows = list(csv.DictReader(file))
    return [r['description'] for r in rows], [r['category'] for r in rows]


def make_model():
    return Pipeline([('tfidf', TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                     ('classifier', LogisticRegression(max_iter=1000))])


def train_model():
    texts, labels = load_data()
    return make_model().fit(texts, labels)


if __name__ == '__main__':
    texts, labels = load_data()
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.25, random_state=42, stratify=labels)
    model = make_model().fit(x_train, y_train)
    print(classification_report(y_test, model.predict(x_test), zero_division=0))
    print('Synthetic examples only; not evidence of real-world accuracy.')
