import os.path
import tempfile
import traceback

from flask import Blueprint, Request, flash, redirect, render_template, request, send_file, url_for
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from backend import PieceInput, cache_utils, config, make_report
from backend.config import logger

main_bp = Blueprint("main", __name__)


def allowed_file(filename: None | str) -> bool:
    return not filename or os.path.splitext(filename)[1] in config.ALLOWED_EXTENSIONS


def load_file(
    file: FileStorage, hash: str, start_distance: float, end_distance: float
) -> PieceInput:
    if file.filename:
        basename = os.path.basename(file.filename)
        name, _ = os.path.splitext(basename)

        filename = secure_filename(file.filename)
        _, filepath = tempfile.mkstemp(suffix=filename, dir=config.UPLOAD_FOLDER)
        file.save(filepath)
        return PieceInput(
            name=name,
            id=filepath,
            start_distance=start_distance,
            end_distance=end_distance,
            input_type="file",
        )
    else:
        hash, basename = hash.split("/", maxsplit=1)
        name, _ = os.path.splitext(basename)
        return PieceInput(
            id=hash,
            name=name,
            input_type="hash",
            start_distance=start_distance,
            end_distance=end_distance,
        )


def read_request(request: Request) -> list[PieceInput]:
    """Parse raw request into `PieceInput`.
    May raise errors."""

    start_distance1 = float(request.form["start_distance1"])
    end_distance1 = float(request.form["end_distance1"])
    hash1 = request.form["excel_file1_hash"]
    start_distance2 = float(request.form["start_distance2"])
    end_distance2 = float(request.form["end_distance2"])
    hash2 = request.form["excel_file2_hash"]

    file1 = request.files["excel_file1"]
    file2 = request.files["excel_file2"]

    if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
        raise ValueError("Please upload valid .xlsx files only.")

    piece_inputs = [
        load_file(file, hash, start_distance, end_distance)
        for file, hash, start_distance, end_distance in [
            (file1, hash1, start_distance1, end_distance1),
            (file2, hash2, start_distance2, end_distance2),
        ]
    ]
    return piece_inputs


@main_bp.route("/", methods=["GET", "POST"])
def main():
    if request.method == "POST":
        try:
            piece_inputs = read_request(request)
            report_path = make_report(piece_inputs)
            logger.debug(f"Sending file {report_path}.")
            return send_file(report_path)

        except Exception as e:
            logger.error(traceback.format_exc())
            flash(f"Error: {str(e)}", "error")

        return redirect(url_for(".main"))

    file_hashes = list(cache_utils.get_cached_hashes())
    return render_template("form.html", file_hashes=file_hashes)
