import os
from urllib.parse import quote

from flask import Flask, Response, render_template, request

from config import config
from database import DatabaseManager, GithubProfile
from github_client import GitHubAPIError, GitHubClient, GitHubClientError
from seo_engine import SEOEngine


app = Flask(__name__)
db_manager = DatabaseManager(config.database_url)
github = GitHubClient()
seo_engine = SEOEngine()


def public_base_url() -> str:
    configured = os.environ.get("PUBLIC_BASE_URL")
    if configured:
        return configured.rstrip("/")
    return request.url_root.rstrip("/")


@app.route("/")
def index():
    session = db_manager.Session()
    try:
        profiles = session.query(GithubProfile).order_by(GithubProfile.username).all()
        profile_data = [
            {
                "username": profile.username,
                "name": profile.name or profile.username,
                "bio": profile.bio or "",
            }
            for profile in profiles
        ]
    finally:
        session.close()

    return render_template(
        "index.html",
        profiles=profile_data,
        base_url=public_base_url(),
    )


@app.route("/search")
def search():
    username = request.args.get("username", "").strip().lstrip("@")
    if not username:
        return render_template("index.html", profiles=[], error="Enter a GitHub username.")
    return profile(username)


@app.route("/profile/<username>")
def profile(username):
    username = username.strip().lstrip("@")
    if not username or not all(char.isalnum() or char == "-" for char in username):
        return render_template("404.html", error="Invalid GitHub username."), 404

    try:
        profile_data = github.get_user_profile(username)
        markup = seo_engine.generate_schema_markup(profile_data)
        db_manager.upsert_profile(username, profile_data, markup)
    except GitHubAPIError as error:
        if error.status_code == 404:
            return render_template("404.html", error=f"GitHub user '{username}' was not found."), 404
        return render_template("error.html", error=str(error)), 502
    except GitHubClientError as error:
        return render_template("error.html", error=str(error)), 502

    session = db_manager.Session()
    try:
        stored = session.query(GithubProfile).filter_by(username=username).first()
        if stored:
            profile_data = {
                "login": stored.username,
                "name": stored.name or stored.username,
                "bio": stored.bio or "",
                "html_url": f"https://github.com/{stored.username}",
                "avatar_url": profile_data.get("avatar_url", ""),
            }
    finally:
        session.close()

    return render_template(
        "profile.html",
        profile=profile_data,
        seo_markup=markup,
        base_url=public_base_url(),
    )


@app.route("/robots.txt")
def robots():
    content = f"User-agent: *\nAllow: /\n\nSitemap: {public_base_url()}/sitemap.xml\n"
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    base_url = public_base_url()
    session = db_manager.Session()
    try:
        usernames = [
            username
            for (username,) in session.query(GithubProfile.username).order_by(GithubProfile.username).all()
        ]
    finally:
        session.close()

    urls = [f"{base_url}/"]
    urls.extend(f"{base_url}/profile/{quote(username, safe='')}" for username in usernames)
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        xml.append("  <url>")
        xml.append(f"    <loc>{url}</loc>")
        xml.append("  </url>")
    xml.append("</urlset>")
    return Response("\n".join(xml), mimetype="application/xml")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
