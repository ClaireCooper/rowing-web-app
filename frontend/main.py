import os.path

from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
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


@main_bp.route("/", methods=["GET", "POST"])
def main():
    if request.method == "POST":
        try:
            # Get form data
            start_distance1 = float(request.form.get("startDistance1", 0))
            end_distance1 = float(request.form.get("endDistance1", 0))
            start_distance2 = float(request.form.get("startDistance2", 0))
            end_distance2 = float(request.form.get("endDistance2", 0))

            # Validate distances
            if start_distance1 >= end_distance1:
                flash("Dataset 1: End distance must be greater than start distance.", "error")
                return redirect(url_for(".main"))

            if start_distance2 >= end_distance2:
                flash("Dataset 2: End distance must be greater than start distance.", "error")
                return redirect(url_for(".main"))

            # Handle file uploads
            file1 = request.files.get("excelFile1")
            file2 = request.files.get("excelFile2")

            if not file1 or not file2:
                flash("Please upload both Excel files.", "error")
                return redirect(url_for(".main"))

            if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
                flash("Please upload valid .xlsx files only.", "error")
                return redirect(url_for(".main"))

            # Save uploaded files
            filename1 = secure_filename(file1.filename)
            filename2 = secure_filename(file2.filename)

            filepath1 = os.path.join(UPLOAD_FOLDER, filename1)
            filepath2 = os.path.join(UPLOAD_FOLDER, filename2)

            file1.save(filepath1)
            file2.save(filepath2)

            try:
                name1, _ = os.path.splitext(os.path.basename(filename1))
                name2, _ = os.path.splitext(os.path.basename(filename2))
                piece_inputs = [
                    PieceInput(
                        name=name1,
                        filename=filepath1,
                        start_distance=start_distance1,
                        end_distance=end_distance1,
                    ),
                    PieceInput(
                        name=name2,
                        filename=filepath2,
                        start_distance=start_distance2,
                        end_distance=end_distance2,
                    ),
                ]
                report_path = make_report(piece_inputs)
                return send_file(report_path, as_attachment=True)

            except Exception as e:
                flash(f"Error processing files: {str(e)}", "error")
        except ValueError:
            flash("Please enter valid numeric values for distances.", "error")
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "error")

        return redirect(url_for(".main"))

    return render_template("form.html")
