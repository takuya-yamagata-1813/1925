from flask import Blueprint, current_app, render_template

page_bp = Blueprint("page", __name__)


@page_bp.get("/")
def index() -> str:
    timer_settings = {
        "work_seconds": current_app.config["WORK_SECONDS"],
        "short_break_seconds": current_app.config["SHORT_BREAK_SECONDS"],
        "long_break_seconds": current_app.config["LONG_BREAK_SECONDS"],
    }
    return render_template("index.html", timer_settings=timer_settings)
