from flask import Blueprint, render_template
from werkzeug.exceptions import HTTPException

error = Blueprint("error", __name__)


@error.app_errorhandler(HTTPException)
def handle_error(e) -> tuple[str, int]:
    code = e.code
    return render_template("error.html", code=code), code
