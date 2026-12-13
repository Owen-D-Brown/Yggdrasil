from flask import Flask, Blueprint, current_app, session, request, render_template, redirect, url_for, abort

from bifrost_engine.bifrost import get_articles

app = Flask(__name__)


@app.get("/")
def landing():
    articles, locations = get_articles()
    return render_template("landing.html", articles=articles, locations=locations)

if __name__ == "__main__":
    app.run()
