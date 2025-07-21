import os.path
import tempfile
import traceback

from flask import Blueprint, Request, flash, redirect, render_template, request, send_file, url_for
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from backend import PieceInput, make_report

main_bp = Blueprint("main", __name__)


# Configuration
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"xlsx"}

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_file(file: FileStorage, start_distance: float, end_distance: float) -> PieceInput:
    assert file.filename is not None
    filename = secure_filename(file.filename)
    _, filepath = tempfile.mkstemp(suffix=filename, dir=UPLOAD_FOLDER)
    file.save(filepath)

    basename = os.path.basename(file.filename)
    name, _ = os.path.splitext(basename)

    return PieceInput(
        name=name,
        filename=filepath,
        start_distance=start_distance,
        end_distance=end_distance,
    )


def read_request(request: Request) -> list[PieceInput]:
    """Parse raw request into `PieceInput`.
    May raise errors."""

    start_distance1 = float(request.form["startDistance1"])
    end_distance1 = float(request.form["endDistance1"])
    start_distance2 = float(request.form["startDistance2"])
    end_distance2 = float(request.form["endDistance2"])

    file1 = request.files["excelFile1"]
    file2 = request.files["excelFile2"]

    if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
        raise ValueError("Please upload valid .xlsx files only.", "error")

    piece_inputs = [
        load_file(file, start_distance, end_distance)
        for file, start_distance, end_distance in [
            (file1, start_distance1, end_distance1),
            (file2, start_distance2, end_distance2),
        ]
    ]
    return piece_inputs


@main_bp.route("/", methods=["GET", "POST"])
def main():
    if request.method == "POST":
        try:
            piece_inputs = read_request(request)
            report_path = make_report(piece_inputs)
            return send_file(report_path)

        except Exception as e:
            print(traceback.format_exc())
            flash(f"Error: {str(e)}", "error")

        return redirect(url_for(".main"))

    return render_template("form.html")
